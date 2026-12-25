(* Offline crosstest adapter for PIN-R4-libshrincs-full (proof/spec.v +
 * proof/schemes.v shrincs_sf_consume), extracted from ephemeral ShrincsExt
 * derivatives; equiv_check.v kernel-checks equivalence of the 6 substituted
 * mathcomp/arithmetic helpers plus 6 finite SHA-256 differential KATs against
 * unmodified Shrincs.sha256.sha256_bytes.
 *
 * Implements:
 *   - Default (no flags): run_tvs.py one-shot shrincs-vector/1 stdin/stdout protocol
 *   - --capabilities: emit target pin, BIP window, padding, and accurate op lists
 *     (raw_ndjson_ops = 45 direct ops; one_shot_ops = 62 direct + alias/corpus ops)
 *   - --ndjson: newline-delimited JSON batch mode (raw ops or shrincs-vector/1 rows)
 *   - --self-test: cross-check native SHA-256 vs ext_sha256_rocq + leaf-select & consume boundaries
 *   - --sha256-backend=native|extracted: choose SHA-256 hook (default: native)
 *   - --slow: execute feasible deferred vectors (e.g. e2e-keygen-bxmss-d12); keeps
 *     the balanced depth > 64 resource guard active
 *   - --allow-unbounded-depth: explicitly disable the balanced depth > 64 guard
 *)

module Z = Big_int_Z
module J = Yojson.Safe

let pin_id = "PIN-R4-libshrincs-full"
let repo_name = "SHRINCS/libshrincs"
let branch_name = "ssprove/shrincs-rom"
let commit_sha = "8d3798fe60f03e12ad71669e55e1e993d7737029"
let bip_window = "4fe68e3a68fd58be6b0e19436ff6fb7a3357a291"
let vector_format = "shrincs-vector/1"

let direct_spec_ops = [
  "base_2b"; "adrs_pack"; "sha256"; "hmac_sha256"; "thash";
  "f"; "h"; "t_sf"; "t_sl"; "t_k"; "prf"; "h_grind";
  "h_msg_sl"; "h_msg_sf"; "prf_msg_sl"; "prf_msg_sf";
  "wots_c_grind_to_constant_sum"; "wots_c_map_digest";
  "wots_c_pubkey_gen"; "wots_c_sign"; "wots_c_pubkey_from_sig";
  "fxmss_node"; "fxmss_sign"; "fxmss_pubkey_from_sig";
  "shrincs_sf_keygen"; "shrincs_sf_leaf_select"; "shrincs_sf_consume";
  "shrincs_sf_sign"; "shrincs_sf_verify";
  "fors_sk_gen"; "fors_node"; "fors_sign"; "fors_pubkey_from_sig";
  "xmss_node"; "xmss_sign"; "xmss_pubkey_from_sig";
  "hypertree_sign"; "hypertree_verify";
  "slh_dsa_sign"; "slh_dsa_verify";
  "shrincs_keygen"; "shrincs_extract_pubkey"; "shrincs_pubkey_from_seckey";
  "shrincs_sign"; "shrincs_verify";
]

let alias_and_corpus_ops = [
  "adrs_wots_c_prf"; "adrs_wots_c_hash"; "adrs_wots_c_pk";
  "adrs_wots_c_grind"; "adrs_fxmss_tree"; "adrs_wots_tw_hash";
  "structure_shape_boundary"; "thash_h2"; "thash_over_cap";
  "wots_c_f"; "wots_c_prf";
  "wots_c_roundtrip"; "wots_c_keygen_sign"; "wots_c_sign_verify";
  "wots_c_keygen_sign_verify";
  "shrincs_verify_stateful"; "shrincs_sign_verify";
]

let all_supported_ops = direct_spec_ops @ alias_and_corpus_ops

exception Input_error of string * string   (* code, detail *)
exception Skip_row of string * string      (* exact_code, diagnostic *)

let slow_mode = ref false
let allow_unbounded_depth = ref false
let sha256_backend_name = ref "native"

let z_of_int = Z.big_int_of_int
let z_zero = Z.zero_big_int
let z_one = Z.unit_big_int
let z_pow2 n = Z.power_int_positive_int 2 n
let z_u8_max = Z.sub_big_int (z_pow2 8) z_one
let z_u16_max = Z.sub_big_int (z_pow2 16) z_one
let z_u32_max = Z.sub_big_int (z_pow2 32) z_one
let z_u64_max = Z.sub_big_int (z_pow2 64) z_one

let is_valid_op (s : string) : bool =
  let n = String.length s in
  if n < 1 || n > 49 then false
  else
    let c0 = s.[0] in
    if not (c0 >= 'a' && c0 <= 'z') then false
    else
      let ok = ref true in
      for i = 1 to n - 1 do
        let c = s.[i] in
        if not ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c = '_' || c = '-') then
          ok := false
      done;
      !ok

let hex_val c =
  if c >= '0' && c <= '9' then Char.code c - Char.code '0'
  else if c >= 'a' && c <= 'f' then 10 + Char.code c - Char.code 'a'
  else if c >= 'A' && c <= 'F' then 10 + Char.code c - Char.code 'A'
  else raise (Input_error ("invalid_hex", Printf.sprintf "invalid hex char '%c'" c))

let bytes_of_hex ?(label="hex") (s : string) : Z.big_int list =
  let n = String.length s in
  if n mod 2 <> 0 then
    raise (Input_error ("invalid_hex", Printf.sprintf "%s has odd hex length %d" label n));
  List.init (n / 2) (fun i ->
    let hi = hex_val s.[2 * i] in
    let lo = hex_val s.[2 * i + 1] in
    z_of_int ((hi lsl 4) lor lo))

let bytes_of_hex_exact ~label ~expected (s : string) : Z.big_int list =
  let bs = bytes_of_hex ~label s in
  let actual = List.length bs in
  if actual <> expected then
    raise (Input_error ("wrong_width",
      Printf.sprintf "%s expected %d bytes, got %d" label expected actual));
  bs

let hex_of_bytes (bs : Z.big_int list) : string =
  let buf = Buffer.create (List.length bs * 2) in
  List.iter (fun z ->
    let v = Z.int_of_big_int z land 0xff in
    Buffer.add_string buf (Printf.sprintf "%02x" v)
  ) bs;
  Buffer.contents buf

let zeros_list n = List.init n (fun _ -> z_zero)

let take n xs =
  let rec go k acc = function
    | _ when k <= 0 -> List.rev acc
    | [] -> List.rev acc
    | x :: rest -> go (k - 1) (x :: acc) rest
  in
  go n [] xs

let drop n xs =
  let rec go k = function
    | rest when k <= 0 -> rest
    | [] -> []
    | _ :: rest -> go (k - 1) rest
  in
  go n xs

let be_bytes_of_z (n : int) (z : Z.big_int) : Z.big_int list =
  List.init n (fun i ->
    let shift = 8 * (n - 1 - i) in
    let q = Z.shift_right_towards_zero_big_int z shift in
    Z.and_big_int q (z_of_int 0xff))

let z_of_be_bytes (bs : Z.big_int list) : Z.big_int =
  List.fold_left (fun acc b ->
    Z.add_big_int (Z.mult_int_big_int 256 acc) b
  ) z_zero bs

let z_of_string_any (label : string) (s : string) : Z.big_int =
  let s = String.trim s in
  if String.length s = 0 then
    raise (Input_error ("invalid_int", label ^ ": empty integer string"));
  if String.length s >= 2 && s.[0] = '0' && (s.[1] = 'x' || s.[1] = 'X') then
    let hex = String.sub s 2 (String.length s - 2) in
    let n = String.length hex in
    if n = 0 then raise (Input_error ("invalid_int", label ^ ": empty hex integer"));
    let acc = ref z_zero in
    for i = 0 to n - 1 do
      acc := Z.add_big_int (Z.mult_int_big_int 16 !acc) (z_of_int (hex_val hex.[i]))
    done;
    !acc
  else
    try Z.big_int_of_string s
    with _ -> raise (Input_error ("invalid_int", label ^ ": bad decimal " ^ s))

let assoc_opt (key : string) = function
  | `Assoc kvs -> List.assoc_opt key kvs
  | _ -> raise (Input_error ("invalid_request", "expected JSON object"))

let assoc_req (key : string) obj =
  match assoc_opt key obj with
  | Some v -> v
  | None -> raise (Input_error ("missing_field", "missing required field: " ^ key))

let req_str key obj =
  match assoc_req key obj with
  | `String s -> s
  | _ -> raise (Input_error ("invalid_type", key ^ " must be a string"))

let opt_str key obj =
  match assoc_opt key obj with
  | None | Some `Null -> None
  | Some (`String s) -> Some s
  | _ -> raise (Input_error ("invalid_type", key ^ " must be a string or null"))

let req_bool_strict key obj =
  match assoc_req key obj with
  | `Bool b -> b
  | _ -> raise (Input_error ("invalid_expected", key ^ " must be a boolean"))

let opt_bool_strict key obj =
  match assoc_opt key obj with
  | None -> None
  | Some (`Bool b) -> Some b
  | Some _ -> raise (Input_error ("invalid_expected", key ^ " must be a boolean"))

let req_hex key obj = bytes_of_hex ~label:key (req_str key obj)
let req_hex_exact ~len key obj = bytes_of_hex_exact ~label:key ~expected:len (req_str key obj)

let req_z key obj =
  match assoc_req key obj with
  | `Int n -> z_of_int n
  | `Intlit s -> z_of_string_any key s
  | `String s -> z_of_string_any key s
  | _ -> raise (Input_error ("invalid_type", key ^ " must be an integer"))

let opt_z key obj =
  match assoc_opt key obj with
  | None | Some `Null -> None
  | Some (`Int n) -> Some (z_of_int n)
  | Some (`Intlit s) -> Some (z_of_string_any key s)
  | Some (`String s) -> Some (z_of_string_any key s)
  | _ -> raise (Input_error ("invalid_type", key ^ " must be an integer or null"))

let check_range ~label ~max_z z =
  if Z.lt_big_int z z_zero || Z.gt_big_int z max_z then
    raise (Input_error ("out_of_range",
      Printf.sprintf "%s=%s out of range [0, %s]" label (Z.string_of_big_int z) (Z.string_of_big_int max_z)));
  z

let req_u8 key obj = check_range ~label:key ~max_z:z_u8_max (req_z key obj)
let req_u16 key obj = check_range ~label:key ~max_z:z_u16_max (req_z key obj)
let req_u32 key obj = check_range ~label:key ~max_z:z_u32_max (req_z key obj)
let req_u64 key obj = check_range ~label:key ~max_z:z_u64_max (req_z key obj)

let opt_u64 key obj =
  match opt_z key obj with
  | None -> None
  | Some z -> Some (check_range ~label:key ~max_z:z_u64_max z)

(* Centralized strict bool decoding for WotsCPrf (proof/spec.v:210).
 * Validates u8 domain [0, 255] BEFORE emitting exact out_of_domain_bool_shape. *)
let bool_of_shape_strict (label : string) = function
  | `Bool b -> b
  | `Int n ->
      let z = check_range ~label ~max_z:z_u8_max (z_of_int n) in
      if Z.eq_big_int z z_zero then false
      else if Z.eq_big_int z z_one then true
      else raise (Skip_row ("out_of_domain_bool_shape", Printf.sprintf "%s=%d" label n))
  | `Intlit s ->
      let z = check_range ~label ~max_z:z_u8_max (z_of_string_any label s) in
      if Z.eq_big_int z z_zero then false
      else if Z.eq_big_int z z_one then true
      else raise (Skip_row ("out_of_domain_bool_shape", Printf.sprintf "%s=%s" label s))
  | _ -> raise (Input_error ("invalid_type", label ^ " must be bool or uint8 0/1"))

(* Consistent tree_balanced / tree_shape extraction with conflict detection. *)
let req_tree_balanced inp : bool =
  match assoc_opt "tree_balanced" inp, assoc_opt "tree_shape" inp with
  | Some vb, Some vs ->
      let b = bool_of_shape_strict "tree_balanced" vb in
      let s = bool_of_shape_strict "tree_shape" vs in
      if b <> s then
        raise (Input_error ("conflicting_shape", "tree_balanced disagrees with tree_shape"));
      b
  | Some vb, None -> bool_of_shape_strict "tree_balanced" vb
  | None, Some vs -> bool_of_shape_strict "tree_shape" vs
  | None, None -> raise (Input_error ("missing_field", "missing tree_balanced or tree_shape"))

(* Validate and resolve run_tvs.py `keys` map. *)
let validate_keys (keys_j : J.t) : (string * J.t) list =
  match keys_j with
  | `Assoc entries ->
      List.map (fun (k, v) ->
        if String.length (String.trim k) = 0 then
          raise (Input_error ("invalid_keys", "empty key name in keys map"));
        (match v with
         | `Assoc _ ->
             let _ = req_hex "pubkey" v in
             if (match req_str "pubkey" v with "" -> true | _ -> false) then
               raise (Input_error ("invalid_keys", "keys." ^ k ^ ".pubkey must be non-empty"));
             List.iter (fun opt_f ->
               match opt_str opt_f v with
               | Some "" -> raise (Input_error ("invalid_keys", "keys." ^ k ^ "." ^ opt_f ^ " must be non-empty"))
               | Some h -> ignore (bytes_of_hex ~label:("keys." ^ k ^ "." ^ opt_f) h)
               | None -> ()
             ) ["seed"; "sf_structure"; "seckey"];
             (k, v)
         | _ -> raise (Input_error ("invalid_keys", "keys." ^ k ^ " must be an object")))
      ) entries
  | _ -> raise (Input_error ("invalid_keys", "keys must be a JSON object"))

(* Operation-aware keys-map resolution (B03):
 * - Always resolve explicit `key_id`.
 * - Never treat `hmac_sha256`'s literal hex `key` parameter as a keys-map ref.
 * - For all other ops, resolve `key` via the keys map. *)
let resolve_key_fields ~(op : string) (inp : J.t) (keys : (string * J.t) list) : J.t =
  let apply_ref kid kvs =
    match List.assoc_opt kid keys with
    | None -> raise (Input_error ("unknown_key", "key reference not found in keys map: " ^ kid))
    | Some (`Assoc k_fields) ->
        let merged = List.fold_left (fun acc (fk, fv) ->
          if List.mem fk ["pubkey"; "seed"; "sf_structure"; "seckey"] && not (List.mem_assoc fk acc) then
            (fk, fv) :: acc
          else acc
        ) kvs k_fields in
        `Assoc merged
    | Some _ -> raise (Input_error ("invalid_keys", "malformed key entry: " ^ kid))
  in
  if op = "hmac_sha256" then
    match assoc_opt "key_id" inp, inp with
    | Some (`String kid), `Assoc kvs -> apply_ref kid kvs
    | Some _, _ -> raise (Input_error ("invalid_type", "key_id reference must be a string"))
    | None, _ -> inp
  else
    match assoc_opt "key" inp, assoc_opt "key_id" inp, inp with
    | Some (`String kid), None, `Assoc kvs
    | None, Some (`String kid), `Assoc kvs -> apply_ref kid kvs
    | Some _, Some _, _ -> raise (Input_error ("conflicting_key_ref", "specify only one of key or key_id"))
    | Some _, _, _ | _, Some _, _ -> raise (Input_error ("invalid_type", "key reference must be a string"))
    | None, None, _ -> inp

let list_nat_json xs = `List (List.map (fun n -> `Int n) xs)
let opt_z_json = function None -> `Null | Some z -> `String (Z.string_of_big_int z)

let keygen_cache : (string, (Z.big_int list * Z.big_int list) option) Hashtbl.t = Hashtbl.create 16
let cached_shrincs_keygen seed sf =
  let k = hex_of_bytes seed ^ ":" ^ hex_of_bytes sf in
  match Hashtbl.find_opt keygen_cache k with
  | Some v -> v
  | None ->
      let v = Shrincs_spec.ext_shrincs_keygen seed sf in
      Hashtbl.add keygen_cache k v;
      v

let check_keygen_resource_guard (sf : Z.big_int list) =
  let shape = match sf with b0 :: _ -> Z.int_of_big_int b0 | [] -> -1 in
  let depth = match sf with _ :: b1 :: _ -> Z.int_of_big_int b1 | _ -> -1 in
  shape = 1 && depth > 64 && not !allow_unbounded_depth

(* Parse Address constructor JSON for direct adrs_pack / thash / f / h / prf calls *)
let parse_adrs obj =
  let kind = req_str "type" obj in
  match kind with
  | "WotsTwHash" | "wots_tw_hash" ->
      Shrincs_spec.mk_WotsTwHash (req_u8 "height" obj) (req_u64 "index" obj)
        (req_u32 "keypair_index" obj) (req_u32 "chain_index" obj) (req_u32 "hash_index" obj)
  | "WotsTwPrf" | "wots_tw_prf" ->
      Shrincs_spec.mk_WotsTwPrf (req_u8 "height" obj) (req_u64 "index" obj)
        (req_u32 "keypair_index" obj) (req_u32 "chain_index" obj)
  | "WotsTwPk" | "wots_tw_pk" ->
      Shrincs_spec.mk_WotsTwPk (req_u8 "height" obj) (req_u64 "index" obj)
        (req_u32 "keypair_index" obj)
  | "XmssTree" | "xmss_tree" ->
      Shrincs_spec.mk_XmssTree (req_u8 "height" obj) (req_u64 "index" obj)
        (req_u32 "tree_height" obj) (req_u32 "tree_index" obj)
  | "ForsTree" | "fors_tree" ->
      Shrincs_spec.mk_ForsTree (req_u8 "height" obj) (req_u64 "index" obj)
        (req_u32 "keypair_index" obj) (req_u32 "tree_height" obj) (req_u32 "tree_index" obj)
  | "ForsRoots" | "fors_roots" ->
      Shrincs_spec.mk_ForsRoots (req_u8 "height" obj) (req_u64 "index" obj)
        (req_u32 "keypair_index" obj)
  | "ForsPrf" | "fors_prf" ->
      Shrincs_spec.mk_ForsPrf (req_u8 "height" obj) (req_u64 "index" obj)
        (req_u32 "keypair_index" obj) (req_u32 "tree_index" obj)
  | "WotsCHash" | "wots_c_hash" ->
      Shrincs_spec.mk_WotsCHash (req_u8 "height" obj) (req_u64 "index" obj)
        (req_u32 "chain_index" obj) (req_u32 "hash_index" obj)
  | "WotsCPrf" | "wots_c_prf" ->
      let bal = req_tree_balanced obj in
      Shrincs_spec.mk_WotsCPrf (req_u8 "height" obj) (req_u64 "index" obj)
        bal (req_u8 "tree_depth" obj) (req_u32 "chain_index" obj)
  | "WotsCPk" | "wots_c_pk" ->
      Shrincs_spec.mk_WotsCPk (req_u8 "height" obj) (req_u64 "index" obj)
  | "WotsCGrind" | "wots_c_grind" ->
      Shrincs_spec.mk_WotsCGrind (req_u8 "height" obj) (req_u64 "index" obj)
  | "FxmssTree" | "fxmss_tree" ->
      Shrincs_spec.mk_FxmssTree (req_u8 "height" obj) (req_u64 "index" obj)
  | other ->
      raise (Input_error ("unknown_adrs_type", "unknown Address constructor: " ^ other))

(* Decode 22-byte raw ADRS into Address when matching a known fixed-tuple spec op *)
let try_decode_raw_adrs (bs : Z.big_int list) : (int * Shrincs_spec.address) option =
  match bs with
  | _ when List.length bs <> 22 -> None
  | _ ->
      let h = List.nth bs 0 in
      let idx = z_of_be_bytes (take 8 (drop 1 bs)) in
      let ty = Z.int_of_big_int (List.nth bs 9) in
      let w1 = z_of_be_bytes (take 4 (drop 10 bs)) in
      let w2 = z_of_be_bytes (take 4 (drop 14 bs)) in
      let w3 = z_of_be_bytes (take 4 (drop 18 bs)) in
      match ty with
      | 0 -> Some (ty, Shrincs_spec.mk_WotsTwHash h idx w1 w2 w3)
      | 1 -> Some (ty, Shrincs_spec.mk_WotsTwPk h idx w1)
      | 2 -> Some (ty, Shrincs_spec.mk_XmssTree h idx w2 w3)
      | 3 -> Some (ty, Shrincs_spec.mk_ForsTree h idx w1 w2 w3)
      | 4 -> Some (ty, Shrincs_spec.mk_ForsRoots h idx w1)
      | 16 -> Some (ty, Shrincs_spec.mk_WotsCHash h idx w2 w3)
      | 17 -> Some (ty, Shrincs_spec.mk_WotsCPk h idx)
      | 18 -> Some (ty, Shrincs_spec.mk_FxmssTree h idx)
      | _ -> None

(* Invoke typed extracted spec op when (adrs_type, msglen) matches; otherwise
 * evaluate the general preimage reconstruction explicitly labeled as such. *)
let eval_thash (pk_seed : Z.big_int list) (adrs22 : Z.big_int list) (msg : Z.big_int list) =
  let mlen = List.length msg in
  let pre = pk_seed @ zeros_list 48 @ adrs22 @ msg in
  let full32 = Shrincs_spec.ext_sha256 pre in
  let typed_out =
    match try_decode_raw_adrs adrs22 with
    | Some (16, a) when mlen = 16 -> Some (Shrincs_spec.ext_F pk_seed a msg)
    | Some (18, a) when mlen = 32 -> Some (Shrincs_spec.ext_H pk_seed a msg)
    | Some (17, a) when mlen = 512 -> Some (Shrincs_spec.ext_T_sf pk_seed a msg)
    | Some (1, a) when mlen = 560 -> Some (Shrincs_spec.ext_T_sl pk_seed a msg)
    | Some (4, a) when mlen = 160 -> Some (Shrincs_spec.ext_T_k pk_seed a msg)
    | _ -> None
  in
  match typed_out with
  | Some out16 -> (full32, out16, "extracted_spec_op")
  | None -> (full32, take 16 full32, "general_thash_preimage")

(* ========================================================================= *)
(* Independent pad-8 causal explainers (used ONLY inside adjudication after  *)
(* a mismatch against R4 is already detected — NEVER in compute_vector!).    *)
(* ========================================================================= *)

let base_2b_4_32 (bs16 : Z.big_int list) : int list =
  Shrincs_spec.ext_base_2b bs16 4 32

let pad8_h_grind (pk_seed : Z.big_int list) (nh : Z.big_int) (ni : Z.big_int)
    (digest : Z.big_int list) (ctr : Z.big_int) : Z.big_int list =
  let adrs10 = take 10 (Shrincs_spec.ext_adrs_to_bytes (Shrincs_spec.mk_WotsCGrind nh ni)) in
  let pre = pk_seed @ zeros_list 48 @ adrs10 @ digest @ zeros_list 8 @ be_bytes_of_z 2 ctr in
  take 16 (Shrincs_spec.ext_sha256 pre)

let pad8_wots_c_map_digest pk nh ni dig ctr : int list option =
  let h = pad8_h_grind pk nh ni dig ctr in
  let idxs = base_2b_4_32 h in
  let s = List.fold_left ( + ) 0 idxs in
  if s = 240 then Some idxs else None

let pad8_wots_c_chain (node : Z.big_int list) (start_i : int) (stop_i : int)
    (pk : Z.big_int list) (nh : Z.big_int) (ni : Z.big_int) (ci : int) : Z.big_int list =
  let cur = ref node in
  for j = start_i to stop_i - 1 do
    cur := Shrincs_spec.ext_F pk (Shrincs_spec.mk_WotsCHash nh ni (z_of_int ci) (z_of_int j)) !cur
  done;
  !cur

let pad8_wots_c_sign dig sk pk nh ni bal td : Z.big_int list option =
  let found = ref None in
  let i = ref 0 in
  while !found = None && !i < 65536 do
    let c = z_of_int !i in
    (match pad8_wots_c_map_digest pk nh ni dig c with
     | Some idxs -> found := Some (c, idxs)
     | None -> incr i)
  done;
  match !found with
  | None -> None
  | Some (ctr, idxs) ->
      let chains = List.mapi (fun ci steps ->
        let sk_i = Shrincs_spec.ext_PRF pk sk (Shrincs_spec.mk_WotsCPrf nh ni bal td (z_of_int ci)) in
        pad8_wots_c_chain sk_i 0 steps pk nh ni ci
      ) idxs in
      Some (be_bytes_of_z 2 ctr @ List.concat chains)

let pad8_wots_c_pubkey_from_sig sig_ dig pk nh ni : Z.big_int list option =
  if List.length sig_ <> 514 then None
  else
    let ctr = z_of_be_bytes (take 2 sig_) in
    match pad8_wots_c_map_digest pk nh ni dig ctr with
    | None -> None
    | Some idxs ->
        let chains = List.mapi (fun ci start_i ->
          let elem = take 16 (drop (2 + ci * 16) sig_) in
          pad8_wots_c_chain elem start_i 15 pk nh ni ci
        ) idxs in
        Some (Shrincs_spec.ext_T_sf pk (Shrincs_spec.mk_WotsCPk nh ni) (List.concat chains))

let pad8_shrincs_sf_verify msg sig_ ctx pk : bool =
  if List.length ctx > 255 || List.length pk <> 48 then false
  else
    match sig_ with
    | [] -> false
    | ind :: _ ->
        let lh_i = Z.int_of_big_int ind in
        if lh_i = 255 then false
        else
          let ld = 255 - lh_i in
          let idx_sz = (min ld 64 + 7) / 8 in
          let expected_len = 17 + idx_sz + 2 + 512 + ld * 16 in
          if List.length sig_ <> expected_len then false
          else
            let pk_seed = take 16 pk in
            let sl_root = take 16 (drop 16 pk) in
            let sf_root = take 16 (drop 32 pk) in
            let r = take 16 (drop 1 sig_) in
            let li = z_of_be_bytes (take idx_sz (drop 17 sig_)) in
            let max_li = z_pow2 (min 64 ld) in
            if Z.ge_big_int li max_li then false
            else
              let fxmss_sig = drop (17 + idx_sz) sig_ in
              let wots_sig = take 514 fxmss_sig in
              let auth = drop 514 fxmss_sig in
              let bound_msg = [z_zero; z_of_int (List.length ctx)] @ ctx @ sl_root @ msg in
              let dig = Shrincs_spec.ext_H_msg_sf r pk_seed sf_root ind li bound_msg in
              match pad8_wots_c_pubkey_from_sig wots_sig dig pk_seed ind li with
              | None -> false
              | Some leaf_pk ->
                  let node = ref leaf_pk in
                  let cur_idx = ref li in
                  for k = 0 to ld - 1 do
                    let sib = take 16 (drop (k * 16) auth) in
                    let parent_idx = Z.shift_right_towards_zero_big_int !cur_idx 1 in
                    let parent = Shrincs_spec.mk_FxmssTree (z_of_int (lh_i + k + 1)) parent_idx in
                    let is_right = Z.eq_big_int (Z.and_big_int !cur_idx z_one) z_one in
                    let combined = if is_right then sib @ !node else !node @ sib in
                    node := Shrincs_spec.ext_H pk_seed parent combined;
                    cur_idx := parent_idx
                  done;
                  hex_of_bytes !node = hex_of_bytes sf_root

(* B01: Verify FULL canonical signature equality including the entire auth path
 * and exact length, PLUS cryptographic verification against sf_root via
 * pad8_shrincs_sf_verify. Rejects any trailing byte change or length mismatch. *)
let pad8_shrincs_sf_sign_matches_sig ~msg ~ctx ~sk ~pk ~ctr ~got_auth ~want_sig_hex : bool =
  let sf = take 2 (drop 64 sk) in
  match Shrincs_spec.ext_shrincs_sf_leaf_select sf ctr with
  | None -> false
  | Some (li, lh) ->
      let sk_seed = take 16 sk in
      let sk_prf = take 16 (drop 16 sk) in
      let pk_seed = take 16 (drop 32 sk) in
      let sl_root = take 16 (drop 48 sk) in
      let sf_root = take 16 (drop 66 sk) in
      let bal = match sf with b0 :: _ -> Z.eq_big_int b0 z_one | [] -> false in
      let td = match sf with _ :: b1 :: _ -> b1 | _ -> z_zero in
      let bound_msg = [z_zero; z_of_int (List.length ctx)] @ ctx @ sl_root @ msg in
      (match Shrincs_spec.ext_PRF_msg_sf sk_prf pk_seed lh li bound_msg with
       | None -> false
       | Some r ->
           let dig = Shrincs_spec.ext_H_msg_sf r pk_seed sf_root lh li bound_msg in
           (match pad8_wots_c_sign dig sk_seed pk_seed lh li bal td with
            | None -> false
            | Some wsig ->
                let ld = 255 - Z.int_of_big_int lh in
                let idx_sz = (min ld 64 + 7) / 8 in
                let expected_len = 17 + idx_sz + 2 + 512 + ld * 16 in
                let full_sig = [lh] @ r @ be_bytes_of_z idx_sz li @ wsig @ got_auth in
                if List.length full_sig <> expected_len then false
                else if String.length want_sig_hex <> expected_len * 2 then false
                else if hex_of_bytes full_sig <> want_sig_hex then false
                else pad8_shrincs_sf_verify msg full_sig ctx pk))

(* ========================================================================= *)
(* Direct Shrincs.spec raw execution for --ndjson mode (and one-shot reuse)  *)
(* ========================================================================= *)

let eval_raw_op (op : string) (inp : J.t) : J.t =
  match op with
  | "base_2b" ->
      let x = req_hex "x" inp in
      let b = Z.int_of_big_int (check_range ~label:"b" ~max_z:(z_of_int 32) (req_z "b" inp)) in
      let outlen = Z.int_of_big_int (check_range ~label:"outlen" ~max_z:(z_of_int 4096) (req_z "outlen" inp)) in
      `Assoc [("status", `String "ok"); ("value", list_nat_json (Shrincs_spec.ext_base_2b x b outlen))]
  | "adrs_pack" ->
      let a = parse_adrs inp in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a)))]
  | "adrs_wots_c_prf" ->
      let bal = req_tree_balanced inp in
      let a = Shrincs_spec.mk_WotsCPrf (req_u8 "node_height" inp) (req_u64 "node_index" inp)
                bal (req_u8 "tree_depth" inp) (req_u32 "chain_index" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a)))]
  | "structure_shape_boundary" ->
      let bal = bool_of_shape_strict "tree_shape" (assoc_req "tree_shape" inp) in
      let td = req_u8 "tree_depth" inp in
      let a = Shrincs_spec.mk_WotsCPrf z_zero z_zero bal td z_zero in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a)))]
  | "adrs_wots_c_hash" ->
      let a = Shrincs_spec.mk_WotsCHash (req_u8 "node_height" inp) (req_u64 "node_index" inp)
                (req_u32 "chain_index" inp) (req_u32 "hash_index" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a)))]
  | "adrs_wots_c_pk" ->
      let a = Shrincs_spec.mk_WotsCPk (req_u8 "node_height" inp) (req_u64 "node_index" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a)))]
  | "adrs_wots_c_grind" ->
      let a = Shrincs_spec.mk_WotsCGrind (req_u8 "node_height" inp) (req_u64 "node_index" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a)))]
  | "adrs_fxmss_tree" ->
      let a = Shrincs_spec.mk_FxmssTree (req_u8 "node_height" inp) (req_u64 "node_index" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a)))]
  | "adrs_wots_tw_hash" ->
      let kp = (match assoc_opt "keypair" inp with Some _ -> req_u32 "keypair" inp | None -> req_u32 "keypair_index" inp) in
      let tr = (match assoc_opt "tree" inp with Some _ -> req_u64 "tree" inp | None -> req_u64 "index" inp) in
      let ly = (match assoc_opt "layer" inp with Some _ -> req_u8 "layer" inp | None -> req_u8 "height" inp) in
      let a = Shrincs_spec.mk_WotsTwHash ly tr kp (req_u32 "chain_index" inp) (req_u32 "hash_index" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a)))]
  | "sha256" ->
      let msg = (match assoc_opt "msg" inp with Some _ -> req_hex "msg" inp | None -> req_hex "message" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_sha256 msg)))]
  | "hmac_sha256" ->
      let k = req_hex "key" inp and m = req_hex "message" inp in
      (match Shrincs_spec.ext_hmac_sha256 k m with
       | Some d -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes d))]
       | None -> `Assoc [("status", `String "none")])
  | "thash" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let adrs = req_hex_exact ~len:22 "adrs" inp in
      let msg = req_hex "msg" inp in
      let (_h32, out16, kind) = eval_thash pk adrs msg in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes out16)); ("execution_kind", `String kind)]
  | "f" | "wots_c_f" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let msg = req_hex_exact ~len:16 "msg" inp in
      let a =
        match assoc_opt "adrs" inp with
        | Some (`Assoc _ as ao) -> parse_adrs ao
        | _ -> Shrincs_spec.mk_WotsCHash (req_u8 "node_height" inp) (req_u64 "node_index" inp)
                 (req_u32 "chain_index" inp) (req_u32 "hash_index" inp)
      in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_F pk a msg)))]
  | "h" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let msg = req_hex_exact ~len:32 "msg" inp in
      let a = parse_adrs (assoc_req "adrs" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_H pk a msg)))]
  | "t_sf" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let msg = req_hex_exact ~len:512 "msg" inp in
      let a = parse_adrs (assoc_req "adrs" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_T_sf pk a msg)))]
  | "t_sl" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let msg = req_hex_exact ~len:560 "msg" inp in
      let a = parse_adrs (assoc_req "adrs" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_T_sl pk a msg)))]
  | "t_k" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let msg = req_hex_exact ~len:160 "msg" inp in
      let a = parse_adrs (assoc_req "adrs" inp) in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_T_k pk a msg)))]
  | "prf" | "wots_c_prf" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let sk = req_hex_exact ~len:16 "sk_seed" inp in
      let a =
        match assoc_opt "adrs" inp with
        | Some (`Assoc _ as ao) -> parse_adrs ao
        | _ ->
            let bal = req_tree_balanced inp in
            Shrincs_spec.mk_WotsCPrf (req_u8 "node_height" inp) (req_u64 "node_index" inp)
              bal (req_u8 "tree_depth" inp) (req_u32 "chain_index" inp)
      in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_PRF pk sk a)))]
  | "h_grind" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let dig = req_hex_exact ~len:32 "digest" inp in
      let nh = req_u8 "node_height" inp and ni = req_u64 "node_index" inp
      and ctr = req_u16 "counter" inp in
      let a = Shrincs_spec.mk_WotsCGrind nh ni in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_H_grind pk a dig ctr)))]
  | "h_msg_sl" ->
      let r = req_hex_exact ~len:16 "r" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and sl = req_hex_exact ~len:16 "sl_root" inp and m = req_hex "message" inp in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_H_msg_sl r pk sl m)))]
  | "h_msg_sf" ->
      let r = req_hex_exact ~len:16 "r" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and sf = req_hex_exact ~len:16 "sf_root" inp and lh = req_u8 "leaf_height" inp
      and li = req_u64 "leaf_index" inp and m = req_hex "message" inp in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_H_msg_sf r pk sf lh li m)))]
  | "prf_msg_sl" ->
      let sk = req_hex_exact ~len:16 "sk_prf" inp and opt = req_hex_exact ~len:16 "opt_rand" inp
      and m = req_hex "message" inp in
      (match Shrincs_spec.ext_PRF_msg_sl sk opt m with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "prf_msg_sf" ->
      let sk = req_hex_exact ~len:16 "sk_prf" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and lh = req_u8 "leaf_height" inp and li = req_u64 "leaf_index" inp and m = req_hex "message" inp in
      (match Shrincs_spec.ext_PRF_msg_sf sk pk lh li m with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "wots_c_grind_to_constant_sum" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp and dig = req_hex_exact ~len:32 "digest" inp
      and nh = req_u8 "node_height" inp and ni = req_u64 "node_index" inp in
      (match Shrincs_spec.ext_wots_c_grind pk dig nh ni with
       | Some (ctr, idxs) ->
           `Assoc [("status", `String "ok");
                   ("value", `Assoc [("counter", `Int (Z.int_of_big_int ctr));
                                     ("indexes", list_nat_json idxs)])]
       | None -> `Assoc [("status", `String "none")])
  | "wots_c_map_digest" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp and dig = req_hex_exact ~len:32 "digest" inp
      and nh = req_u8 "node_height" inp and ni = req_u64 "node_index" inp and ctr = req_u16 "counter" inp in
      (match Shrincs_spec.ext_wots_c_map_digest pk dig nh ni ctr with
       | Some idxs -> `Assoc [("status", `String "ok"); ("value", list_nat_json idxs)]
       | None -> `Assoc [("status", `String "none")])
  | "wots_c_pubkey_gen" ->
      let sk = req_hex_exact ~len:16 "sk_seed" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and nh = req_u8 "node_height" inp and ni = req_u64 "node_index" inp
      and bal = req_tree_balanced inp and td = req_u8 "tree_depth" inp in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_wots_c_pubkey_gen sk pk nh ni bal td)))]
  | "wots_c_sign" ->
      let d = (match assoc_opt "message_digest" inp with Some _ -> req_hex_exact ~len:32 "message_digest" inp | None -> req_hex_exact ~len:32 "digest" inp) in
      let sk = req_hex_exact ~len:16 "sk_seed" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and nh = req_u8 "node_height" inp and ni = req_u64 "node_index" inp
      and bal = req_tree_balanced inp and td = req_u8 "tree_depth" inp in
      (match Shrincs_spec.ext_wots_c_sign d sk pk nh ni bal td with
       | Some s -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes s))]
       | None -> `Assoc [("status", `String "none")])
  | "wots_c_pubkey_from_sig" ->
      let sig_ = req_hex_exact ~len:514 "signature" inp in
      let d = (match assoc_opt "message_digest" inp with Some _ -> req_hex_exact ~len:32 "message_digest" inp | None -> req_hex_exact ~len:32 "digest" inp) in
      let pk = req_hex_exact ~len:16 "pk_seed" inp
      and nh = req_u8 "node_height" inp and ni = req_u64 "node_index" inp in
      (match Shrincs_spec.ext_wots_c_pubkey_from_sig sig_ d pk nh ni with
       | Some wpk -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes wpk))]
       | None -> `Assoc [("status", `String "none")])
  | "fxmss_node" ->
      let sk = req_hex_exact ~len:16 "sk_seed" inp and ni = req_u64 "node_index" inp
      and nh = req_u8 "node_height" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and bal = req_tree_balanced inp and td = req_u8 "tree_depth" inp in
      (match Shrincs_spec.ext_fxmss_node sk ni nh pk bal td with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "fxmss_sign" ->
      let d = req_hex_exact ~len:32 "message_digest" inp and sk = req_hex_exact ~len:16 "sk_seed" inp
      and li = req_u64 "leaf_index" inp and lh = req_u8 "leaf_height" inp
      and pk = req_hex_exact ~len:16 "pk_seed" inp
      and bal = req_tree_balanced inp and td = req_u8 "tree_depth" inp in
      (match Shrincs_spec.ext_fxmss_sign d sk li lh pk bal td with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "fxmss_pubkey_from_sig" ->
      let li = req_u64 "leaf_index" inp and lh = req_u8 "leaf_height" inp
      and sig_ = req_hex "signature" inp and d = req_hex_exact ~len:32 "message_digest" inp
      and pk = req_hex_exact ~len:16 "pk_seed" inp in
      (match Shrincs_spec.ext_fxmss_pubkey_from_sig li lh sig_ d pk with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "fors_sk_gen" ->
      let sk = req_hex_exact ~len:16 "sk_seed" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and l = req_u8 "layer" inp and ta = req_u64 "tree_address" inp
      and ki = req_u32 "keypair_index" inp and ni = req_u32 "node_index" inp in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_fors_sk_gen sk pk l ta ki ni)))]
  | "fors_node" ->
      let sk = req_hex_exact ~len:16 "sk_seed" inp and ni = req_u32 "node_index" inp
      and nh = req_u32 "node_height" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and l = req_u8 "layer" inp and ta = req_u64 "tree_address" inp and ki = req_u32 "keypair_index" inp in
      (match Shrincs_spec.ext_fors_node sk ni nh pk l ta ki with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "fors_sign" ->
      let d = req_hex_exact ~len:17 "message_digest" inp and sk = req_hex_exact ~len:16 "sk_seed" inp
      and pk = req_hex_exact ~len:16 "pk_seed" inp and l = req_u8 "layer" inp
      and ta = req_u64 "tree_address" inp and ki = req_u32 "keypair_index" inp in
      (match Shrincs_spec.ext_fors_sign d sk pk l ta ki with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "fors_pubkey_from_sig" ->
      let sig_ = req_hex_exact ~len:2240 "signature" inp and d = req_hex_exact ~len:17 "message_digest" inp
      and pk = req_hex_exact ~len:16 "pk_seed" inp and l = req_u8 "layer" inp
      and ta = req_u64 "tree_address" inp and ki = req_u32 "keypair_index" inp in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_fors_pubkey_from_sig sig_ d pk l ta ki)))]
  | "xmss_node" ->
      let sk = req_hex_exact ~len:16 "sk_seed" inp and ni = req_u32 "node_index" inp
      and nh = req_u32 "node_height" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and l = req_u8 "layer" inp and ta = req_u64 "tree_address" inp in
      (match Shrincs_spec.ext_xmss_node sk ni nh pk l ta with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "xmss_sign" ->
      let m = req_hex_exact ~len:16 "message" inp and sk = req_hex_exact ~len:16 "sk_seed" inp
      and ki = req_u32 "keypair_index" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and l = req_u8 "layer" inp and ta = req_u64 "tree_address" inp in
      (match Shrincs_spec.ext_xmss_sign m sk ki pk l ta with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "xmss_pubkey_from_sig" ->
      let ki = req_u32 "keypair_index" inp and sig_ = req_hex_exact ~len:704 "signature" inp
      and m = req_hex_exact ~len:16 "message" inp and pk = req_hex_exact ~len:16 "pk_seed" inp
      and l = req_u8 "layer" inp and ta = req_u64 "tree_address" inp in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_xmss_pubkey_from_sig ki sig_ m pk l ta)))]
  | "hypertree_sign" ->
      let m = req_hex_exact ~len:16 "message" inp and sk = req_hex_exact ~len:16 "sk_seed" inp
      and pk = req_hex_exact ~len:16 "pk_seed" inp and ti = req_u64 "tree_index" inp and li = req_u32 "leaf_index" inp in
      (match Shrincs_spec.ext_hypertree_sign m sk pk ti li with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "hypertree_verify" ->
      let m = req_hex_exact ~len:16 "message" inp and sig_ = req_hex_exact ~len:3520 "signature" inp
      and pk = req_hex_exact ~len:16 "pk_seed" inp and ti = req_u64 "tree_index" inp
      and li = req_u32 "leaf_index" inp and root = req_hex_exact ~len:16 "sl_root" inp in
      `Assoc [("status", `String "ok"); ("valid", `Bool (Shrincs_spec.ext_hypertree_verify m sig_ pk ti li root))]
  | "slh_dsa_sign" ->
      let m = req_hex "message" inp and ctx = req_hex "ctx" inp
      and sk = req_hex_exact ~len:16 "sk_seed" inp and prf = req_hex_exact ~len:16 "sk_prf" inp
      and pk = req_hex_exact ~len:16 "pk_seed" inp and root = req_hex_exact ~len:16 "sl_root" inp
      and opt = match opt_str "opt_rand" inp with None -> None | Some s -> Some (bytes_of_hex_exact ~label:"opt_rand" ~expected:16 s) in
      (match Shrincs_spec.ext_slh_dsa_sign m ctx sk prf pk root opt with
       | Some v -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes v))]
       | None -> `Assoc [("status", `String "none")])
  | "slh_dsa_verify" ->
      let m = req_hex "message" inp and sig_ = req_hex "signature" inp and ctx = req_hex "ctx" inp
      and pk = req_hex_exact ~len:16 "pk_seed" inp and root = req_hex_exact ~len:16 "sl_root" inp in
      `Assoc [("status", `String "ok"); ("valid", `Bool (Shrincs_spec.ext_slh_dsa_verify m sig_ ctx pk root))]
  | "shrincs_keygen" ->
      let seed = req_hex_exact ~len:48 "seed" inp and sf = req_hex_exact ~len:2 "sf_structure" inp in
      if check_keygen_resource_guard sf then
        `Assoc [("status", `String "error");
                ("code", `String "resource_guard_unbounded_balanced_depth");
                ("detail", `String "balanced depth > 64 refused by fast-mode resource guard (proof/spec.v:520-528,720-736)")]
      else
        (match cached_shrincs_keygen seed sf with
         | Some (sk, pk) ->
             `Assoc [("status", `String "ok");
                     ("value", `Assoc [("seckey", `String (hex_of_bytes sk));
                                       ("pubkey", `String (hex_of_bytes pk))])]
         | None -> `Assoc [("status", `String "none")])
  | "shrincs_sf_keygen" ->
      let seed = req_hex_exact ~len:48 "seed" inp and sf = req_hex_exact ~len:2 "sf_structure" inp
      and partner = req_hex_exact ~len:16 "partner" inp in
      if check_keygen_resource_guard sf then
        `Assoc [("status", `String "error");
                ("code", `String "resource_guard_unbounded_balanced_depth");
                ("detail", `String "balanced depth > 64 refused by fast-mode resource guard")]
      else
        (match Shrincs_spec.ext_shrincs_sf_keygen seed sf partner with
         | Some (sk, pk) ->
             `Assoc [("status", `String "ok");
                     ("value", `Assoc [("seckey", `String (hex_of_bytes sk));
                                       ("pubkey", `String (hex_of_bytes pk))])]
         | None -> `Assoc [("status", `String "none")])
  | "shrincs_extract_pubkey" | "shrincs_pubkey_from_seckey" ->
      let sk = req_hex_exact ~len:82 "seckey" inp in
      `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_shrincs_extract_pubkey sk)))]
  | "shrincs_sf_leaf_select" ->
      let sf = req_hex_exact ~len:2 "sf_structure" inp in
      let ctr = opt_u64 "state_ctr" inp in
      (match Shrincs_spec.ext_shrincs_sf_leaf_select sf ctr with
       | Some (li, lh) ->
           `Assoc [("status", `String "ok");
                   ("value", `Assoc [("leaf_index", `String (Z.string_of_big_int li));
                                     ("leaf_height", `Int (Z.int_of_big_int lh))])]
       | None -> `Assoc [("status", `String "none")])
  | "shrincs_sf_consume" ->
      let sf = req_hex_exact ~len:2 "sf_structure" inp in
      let ctr = opt_u64 "state_ctr" inp in
      let (next_ctr, leaf_opt) = Shrincs_spec.ext_shrincs_sf_consume sf ctr in
      let leaf_j =
        match leaf_opt with
        | None -> `Null
        | Some (li, lh) ->
            `Assoc [("leaf_index", `String (Z.string_of_big_int li));
                    ("leaf_height", `Int (Z.int_of_big_int lh))]
      in
      `Assoc [("status", `String "ok");
              ("value", `Assoc [("next_state_ctr", opt_z_json next_ctr);
                                ("leaf", leaf_j)])]
  | "shrincs_sf_sign" ->
      let m = req_hex "message" inp and ctx = req_hex "ctx" inp
      and sk = req_hex_exact ~len:82 "seckey" inp and ctr = opt_u64 "state_ctr" inp in
      (match Shrincs_spec.ext_shrincs_sf_sign m ctx sk ctr with
       | Some s -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes s))]
       | None -> `Assoc [("status", `String "none")])
  | "shrincs_sf_verify" ->
      let m = req_hex "message" inp and sig_ = req_hex "signature" inp
      and ctx = req_hex "ctx" inp and pk = req_hex_exact ~len:48 "pubkey" inp in
      `Assoc [("status", `String "ok"); ("valid", `Bool (Shrincs_spec.ext_shrincs_sf_verify m sig_ ctx pk))]
  | "shrincs_sign" ->
      let m = req_hex "message" inp and ctx = req_hex "ctx" inp
      and sk = req_hex_exact ~len:82 "seckey" inp and ctr = opt_u64 "state_ctr" inp
      and opt = match opt_str "opt_rand" inp with None -> None | Some s -> Some (bytes_of_hex_exact ~label:"opt_rand" ~expected:16 s) in
      (match Shrincs_spec.ext_shrincs_sign m ctx sk ctr opt with
       | Some s -> `Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes s))]
       | None -> `Assoc [("status", `String "none")])
  | "shrincs_verify" | "shrincs_verify_stateful" ->
      let m = req_hex "message" inp and sig_ = req_hex "signature" inp
      and ctx = req_hex "ctx" inp and pk = req_hex_exact ~len:48 "pubkey" inp in
      `Assoc [("status", `String "ok"); ("valid", `Bool (Shrincs_spec.ext_shrincs_verify m sig_ ctx pk))]
  | other ->
      raise (Input_error ("unknown_op", "unsupported operation: " ^ other))

(* ========================================================================= *)
(* Two-phase vector pipeline (H01):                                          *)
(*   Phase 1: compute_vector   — takes ONLY (op, vid, inp); NEVER sees exp!  *)
(*   Phase 2: adjudicate_vector — strictly compares computed against exp!    *)
(* ========================================================================= *)

type computed =
  | CV_Verify of { valid : bool; wrapper_reject : bool; totalized_ctx256 : bool; msg : Z.big_int list; sig_ : Z.big_int list; ctx : Z.big_int list; pk : Z.big_int list }
  | CV_Adrs of string
  | CV_Sha256 of string
  | CV_Thash of { full32 : string; out16 : string; kind : string }
  | CV_HGrind of { got : string; pk : Z.big_int list; dig : Z.big_int list; nh : Z.big_int; ni : Z.big_int; ctr : Z.big_int }
  | CV_WotsCRoundtrip of { pk : string; sig_bs : Z.big_int list; sig_hex : string; ctr : int; self_ok : bool; dig : Z.big_int list; sk : Z.big_int list; pk_seed : Z.big_int list; nh : Z.big_int; ni : Z.big_int; bal : bool; td : Z.big_int }
  | CV_WotsCDualRec of { g_res : string option; m_res : string option; g_sig : Z.big_int list; m_sig : Z.big_int list; dig : Z.big_int list; pk_seed : Z.big_int list; nh : Z.big_int; ni : Z.big_int }
  | CV_WotsCSingleRec of { res : string option; wrapper_stub_reject : bool; dig : Z.big_int list; pk_seed : Z.big_int list; nh : Z.big_int; ni : Z.big_int; sig_ : Z.big_int list }
  | CV_Keygen of { res : (string * string * string) option; totalized_bad_shape : bool; depth_guard_case : bool; resource_guard : bool; deferred : bool }
  | CV_SignVerify of { sig_opt : Z.big_int list option; self_ok : bool; used_stateful : bool; msg : Z.big_int list; ctx : Z.big_int list; sk : Z.big_int list; pk : Z.big_int list; ctr : Z.big_int option; input_ref_sig : string option }
  | CV_RawResult of J.t

let compute_vector ~(op : string) ~(vid : string) ~(inp : J.t) : computed =
  match op with
  | "shrincs_verify" | "shrincs_verify_stateful" ->
      let msg = match assoc_opt "message" inp with Some _ -> req_hex "message" inp | None -> req_hex "msg" inp in
      let sig_ = match assoc_opt "signature" inp with Some _ -> req_hex "signature" inp | None -> req_hex "sig" inp in
      let ctx = req_hex "ctx" inp in
      let pk = req_hex "pubkey" inp in
      if List.length pk <> 48 then
        CV_Verify { valid = false; wrapper_reject = true; totalized_ctx256 = false; msg; sig_; ctx; pk }
      else
        let valid = Shrincs_spec.ext_shrincs_verify msg sig_ ctx pk in
        CV_Verify { valid; wrapper_reject = false; totalized_ctx256 = (List.length ctx > 255); msg; sig_; ctx; pk }

  | "adrs_wots_c_prf" ->
      let bal = req_tree_balanced inp in
      let a = Shrincs_spec.mk_WotsCPrf (req_u8 "node_height" inp) (req_u64 "node_index" inp)
                bal (req_u8 "tree_depth" inp) (req_u32 "chain_index" inp) in
      CV_Adrs (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a))

  | "adrs_wots_c_hash" ->
      let a = Shrincs_spec.mk_WotsCHash (req_u8 "node_height" inp) (req_u64 "node_index" inp)
                (req_u32 "chain_index" inp) (req_u32 "hash_index" inp) in
      CV_Adrs (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a))

  | "adrs_wots_c_pk" ->
      let a = Shrincs_spec.mk_WotsCPk (req_u8 "node_height" inp) (req_u64 "node_index" inp) in
      CV_Adrs (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a))

  | "adrs_wots_c_grind" ->
      let a = Shrincs_spec.mk_WotsCGrind (req_u8 "node_height" inp) (req_u64 "node_index" inp) in
      CV_Adrs (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a))

  | "adrs_fxmss_tree" ->
      let a = Shrincs_spec.mk_FxmssTree (req_u8 "node_height" inp) (req_u64 "node_index" inp) in
      CV_Adrs (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a))

  | "adrs_wots_tw_hash" ->
      let a = Shrincs_spec.mk_WotsTwHash (req_u8 "layer" inp) (req_u64 "tree" inp)
                (req_u32 "keypair" inp) (req_u32 "chain_index" inp) (req_u32 "hash_index" inp) in
      CV_Adrs (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a))

  | "structure_shape_boundary" ->
      let bal = bool_of_shape_strict "tree_shape" (assoc_req "tree_shape" inp) in
      let td = req_u8 "tree_depth" inp in
      let a = Shrincs_spec.mk_WotsCPrf z_zero z_zero bal td z_zero in
      CV_Adrs (hex_of_bytes (Shrincs_spec.ext_adrs_to_bytes a))

  | "sha256" ->
      let msg = match assoc_opt "msg" inp with Some _ -> req_hex "msg" inp | None -> req_hex "message" inp in
      CV_Sha256 (hex_of_bytes (Shrincs_spec.ext_sha256 msg))

  | "thash_over_cap" ->
      raise (Skip_row ("outside_fixed_tuple_thash", "over-capacity thash message outside spec.v fixed tuples"))

  | "thash" | "thash_h2" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let adrs = req_hex_exact ~len:22 "adrs" inp in
      let msg_raw = req_str "msg" inp in
      let msg =
        if msg_raw = "affine-v1" then
          let n = Z.int_of_big_int (check_range ~label:"msg_len" ~max_z:(z_of_int 4096) (req_z "msg_len" inp)) in
          List.init n (fun i -> z_of_int ((0x9d * i + 0x3b * n + 0x11) land 0xff))
        else
          bytes_of_hex ~label:"msg" msg_raw
      in
      let (full32, out16, kind) = eval_thash pk adrs msg in
      CV_Thash { full32 = hex_of_bytes full32; out16 = hex_of_bytes out16; kind }

  | "wots_c_f" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let msg = req_hex_exact ~len:16 "msg" inp in
      let a = Shrincs_spec.mk_WotsCHash (req_u8 "node_height" inp) (req_u64 "node_index" inp)
                (req_u32 "chain_index" inp) (req_u32 "hash_index" inp) in
      CV_RawResult (`Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_F pk a msg)))])

  | "wots_c_prf" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let sk = req_hex_exact ~len:16 "sk_seed" inp in
      let bal = req_tree_balanced inp in
      let a = Shrincs_spec.mk_WotsCPrf (req_u8 "node_height" inp) (req_u64 "node_index" inp)
                bal (req_u8 "tree_depth" inp) (req_u32 "chain_index" inp) in
      CV_RawResult (`Assoc [("status", `String "ok"); ("value", `String (hex_of_bytes (Shrincs_spec.ext_PRF pk sk a)))])

  | "h_grind" ->
      let pk = req_hex_exact ~len:16 "pk_seed" inp in
      let dig = req_hex_exact ~len:32 "digest" inp in
      let nh = req_u8 "node_height" inp and ni = req_u64 "node_index" inp
      and ctr = req_u16 "counter" inp in
      let a = Shrincs_spec.mk_WotsCGrind nh ni in
      let got = hex_of_bytes (Shrincs_spec.ext_H_grind pk a dig ctr) in
      CV_HGrind { got; pk; dig; nh; ni; ctr }

  | "wots_c_roundtrip" | "wots_c_keygen_sign" | "wots_c_sign_verify" | "wots_c_keygen_sign_verify" ->
      let dig = match assoc_opt "message_digest" inp with Some _ -> req_hex_exact ~len:32 "message_digest" inp | None -> req_hex_exact ~len:32 "digest" inp in
      let sk = req_hex_exact ~len:16 "sk_seed" inp in
      let pk_seed = req_hex_exact ~len:16 "pk_seed" inp in
      let nh = req_u8 "node_height" inp in
      let ni = req_u64 "node_index" inp in
      let bal = req_tree_balanced inp in
      let td = req_u8 "tree_depth" inp in
      let got_pk = hex_of_bytes (Shrincs_spec.ext_wots_c_pubkey_gen sk pk_seed nh ni bal td) in
      let sig_bs =
        match Shrincs_spec.ext_wots_c_sign dig sk pk_seed nh ni bal td with
        | Some s -> s
        | None -> raise (Input_error ("grind_exhausted", "wots_c_sign returned None"))
      in
      let sig_hex = hex_of_bytes sig_bs in
      let ctr = match sig_bs with b0 :: b1 :: _ -> (Z.int_of_big_int b0 lsl 8) lor (Z.int_of_big_int b1) | _ -> -1 in
      let self_ok =
        match Shrincs_spec.ext_wots_c_pubkey_from_sig sig_bs dig pk_seed nh ni with
        | Some rpk -> hex_of_bytes rpk = got_pk
        | None -> false
      in
      CV_WotsCRoundtrip { pk = got_pk; sig_bs; sig_hex; ctr; self_ok; dig; sk; pk_seed; nh; ni; bal; td }

  | "wots_c_pubkey_from_sig" ->
      let dig = match assoc_opt "message_digest" inp with Some _ -> req_hex_exact ~len:32 "message_digest" inp | None -> req_hex_exact ~len:32 "digest" inp in
      let pk_seed = req_hex_exact ~len:16 "pk_seed" inp in
      let nh = req_u8 "node_height" inp in
      let ni = req_u64 "node_index" inp in
      (match assoc_opt "genuine_c2_sig" inp with
       | Some (`String g_hex) ->
           let m_hex = req_str "mutated_counter_sig" inp in
           let g_sig = bytes_of_hex_exact ~label:"genuine_c2_sig" ~expected:514 g_hex in
           let m_sig = bytes_of_hex_exact ~label:"mutated_counter_sig" ~expected:514 m_hex in
           let g_res = Option.map hex_of_bytes (Shrincs_spec.ext_wots_c_pubkey_from_sig g_sig dig pk_seed nh ni) in
           let m_res = Option.map hex_of_bytes (Shrincs_spec.ext_wots_c_pubkey_from_sig m_sig dig pk_seed nh ni) in
           CV_WotsCDualRec { g_res; m_res; g_sig; m_sig; dig; pk_seed; nh; ni }
       | Some _ -> raise (Input_error ("invalid_type", "genuine_c2_sig must be a string"))
       | None ->
           let sig_ = req_hex "signature" inp in
           if List.length sig_ = 514 then
             let res = Option.map hex_of_bytes (Shrincs_spec.ext_wots_c_pubkey_from_sig sig_ dig pk_seed nh ni) in
             CV_WotsCSingleRec { res; wrapper_stub_reject = false; dig; pk_seed; nh; ni; sig_ }
           else if List.length sig_ = 34 then
             let c = z_of_be_bytes (take 2 sig_) in
             (match Shrincs_spec.ext_wots_c_map_digest pk_seed dig nh ni c with
              | None ->
                  CV_WotsCSingleRec { res = None; wrapper_stub_reject = true; dig; pk_seed; nh; ni; sig_ }
              | Some _ ->
                  raise (Input_error ("wrong_width", Printf.sprintf "signature expected 514 bytes, got %d" (List.length sig_))))
           else
             raise (Input_error ("wrong_width", Printf.sprintf "signature expected 514 bytes, got %d" (List.length sig_))))

  | "shrincs_keygen" ->
      (* B08: ALWAYS validate seed and sf_structure BEFORE checking deferral or resource guard! *)
      let seed = req_hex_exact ~len:48 "seed" inp in
      let sf = req_hex_exact ~len:2 "sf_structure" inp in
      let shape = match sf with b0 :: _ -> Z.int_of_big_int b0 | [] -> -1 in
      let depth = match sf with _ :: b1 :: _ -> Z.int_of_big_int b1 | _ -> -1 in
      let depth_guard_case =
        (shape = 0 && depth = 0) || (shape = 1 && depth = 0) || (shape = 1 && depth > 64)
      in
      if vid = "TVS-000055/e2e-keygen-bxmss-d12" && not !slow_mode then
        CV_Keygen { res = None; totalized_bad_shape = false; depth_guard_case; resource_guard = false; deferred = true }
      else if check_keygen_resource_guard sf then
        CV_Keygen { res = None; totalized_bad_shape = false; depth_guard_case; resource_guard = true; deferred = false }
      else
        let r = cached_shrincs_keygen seed sf in
        let res = Option.map (fun (sk, pk) ->
          (hex_of_bytes sk, hex_of_bytes pk, hex_of_bytes (Shrincs_spec.ext_shrincs_extract_pubkey sk))
        ) r in
        CV_Keygen { res; totalized_bad_shape = (shape >= 2); depth_guard_case; resource_guard = false; deferred = false }

  | "shrincs_sign_verify" ->
      let ctx = req_hex "ctx" inp in
      let ctr = opt_u64 "state_ctr" inp in
      let opt_r = match opt_str "opt_rand" inp with None -> None | Some s -> Some (bytes_of_hex_exact ~label:"opt_rand" ~expected:16 s) in
      let msg = match assoc_opt "message" inp with Some _ -> req_hex "message" inp | None -> req_hex "msg" inp in
      let (sk, pk, input_ref_sig) =
        match assoc_opt "seckey" inp with
        | Some _ ->
            (req_hex_exact ~len:82 "seckey" inp,
             req_hex_exact ~len:48 "pubkey" inp,
             None)
        | None ->
            let seed = req_hex_exact ~len:48 "seed" inp in
            let sf = req_hex_exact ~len:2 "sf_structure" inp in
            let pk_exp = req_hex_exact ~len:48 "pubkey" inp in
            let sig_exp = req_hex "sig" inp in
            (match cached_shrincs_keygen seed sf with
             | Some (sk_g, pk_g) ->
                 if hex_of_bytes pk_g <> hex_of_bytes pk_exp then
                   raise (Input_error ("keygen_pk_mismatch", "derived pubkey does not match input pubkey"));
                 (sk_g, pk_g, Some (hex_of_bytes sig_exp))
             | None -> raise (Input_error ("keygen_failed", "shrincs_keygen returned None")))
      in
      (* B07: Determine actual branch using shrincs_sf_leaf_select (NOT Option.is_none ctr)! *)
      let sf_struct = take 2 (drop 64 sk) in
      let used_stateful = Option.is_some (Shrincs_spec.ext_shrincs_sf_leaf_select sf_struct ctr) in
      let sig_opt = Shrincs_spec.ext_shrincs_sign msg ctx sk ctr opt_r in
      let self_ok =
        match sig_opt with
        | Some s -> Shrincs_spec.ext_shrincs_verify msg s ctx pk
        | None -> false
      in
      CV_SignVerify { sig_opt; self_ok; used_stateful; msg; ctx; sk; pk; ctr; input_ref_sig }

  | other ->
      (* B03: Unify one-shot dispatch with every direct Shrincs.spec raw op! *)
      CV_RawResult (eval_raw_op other inp)

let verdict ?actual ?category ?diagnostic status detail =
  let base = [("status", `String status); ("detail", `String detail)] in
  let base = match category with Some c -> base @ [("category", `String c)] | None -> base in
  let base = match diagnostic with Some d -> base @ [("diagnostic", `String d)] | None -> base in
  match actual with
  | None -> `Assoc base
  | Some a -> `Assoc (base @ [("actual", a)])

let adjudicate_vector ~(op : string) ~(computed : computed) ~(exp : J.t) : J.t =
  match computed with
  | CV_Verify { valid; wrapper_reject; totalized_ctx256; msg; sig_; ctx; pk } ->
      let exp_valid = req_bool_strict "valid" exp in
      if valid = exp_valid then
        let cat =
          if wrapper_reject then "wrapper_invalid_width_reject"
          else if totalized_ctx256 then "totalized"
          else "exact_match"
        in
        let det = if wrapper_reject then "wrapper_invalid_width_reject" else "exact_match" in
        verdict ~actual:(`Bool valid) ~category:cat "pass" det
      else if (not valid) && exp_valid && pad8_shrincs_sf_verify msg sig_ ctx pk then
        verdict ~actual:(`Bool valid) ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
      else
        verdict ~actual:(`Bool valid) ~category:"unexpected" "fail" "unexpected_mismatch"

  | CV_Adrs got ->
      let field = if op = "structure_shape_boundary" then "bool_coerced_adrs" else "adrs" in
      let want = String.lowercase_ascii (req_str field exp) in
      if got = want then verdict ~actual:(`String got) ~category:"exact_match" "pass" "exact_match"
      else verdict ~actual:(`String got) ~category:"unexpected" "fail" "unexpected_mismatch"

  | CV_Sha256 got ->
      let field = if assoc_opt "digest32" exp <> None then "digest32" else "output" in
      let want = String.lowercase_ascii (req_str field exp) in
      if got = want then verdict ~actual:(`String got) ~category:"exact_match" "pass" "exact_match"
      else verdict ~actual:(`String got) ~category:"unexpected" "fail" "unexpected_mismatch"

  | CV_Thash { full32; out16; kind } ->
      (match assoc_opt "out16" exp with
       | Some (`String w16) ->
           let w32 = String.lowercase_ascii (req_str "full_sha256" exp) in
           if out16 = String.lowercase_ascii w16 && full32 = w32 then
             verdict ~actual:(`String out16) ~category:"exact_match" ~diagnostic:kind "pass" "exact_match"
           else
             verdict ~actual:(`String out16) ~category:"unexpected" ~diagnostic:kind "fail" "unexpected_mismatch"
       | Some _ -> raise (Input_error ("invalid_expected", "expected.out16 must be a string"))
       | None ->
           let want = String.lowercase_ascii (req_str "output" exp) in
           if out16 = want then
             verdict ~actual:(`String out16) ~category:"exact_match" ~diagnostic:kind "pass" "exact_match"
           else
             verdict ~actual:(`String out16) ~category:"unexpected" ~diagnostic:kind "fail" "unexpected_mismatch")

  | CV_HGrind { got; pk; dig; nh; ni; ctr } ->
      let want_pad8 =
        match assoc_opt "out16_pad8" exp with
        | Some (`String s) -> String.lowercase_ascii s
        | Some _ -> raise (Input_error ("invalid_expected", "expected.out16_pad8 must be a string"))
        | None -> String.lowercase_ascii (req_str "output" exp)
      in
      if got = want_pad8 then
        verdict ~actual:(`String got) ~category:"exact_match" "pass" "exact_match"
      else
        let pad8_got = hex_of_bytes (pad8_h_grind pk nh ni dig ctr) in
        let pad4_legacy_ok =
          match opt_str "out16_pad4_legacy" exp with
          | Some s -> String.lowercase_ascii s = got
          | None -> true
        in
        if pad8_got = want_pad8 && pad4_legacy_ok then
          verdict ~actual:(`String got) ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
        else
          verdict ~actual:(`String got) ~category:"unexpected" "fail" "unexpected_mismatch"

  | CV_WotsCRoundtrip { pk; sig_hex; ctr; self_ok; dig; sk; pk_seed; nh; ni; bal; td; _ } ->
      if not self_ok then
        verdict ~category:"unexpected" "fail" "wots_c_self_verify_failed"
      else
        let want_pk =
          match assoc_opt "wots_pk" exp with
          | Some (`String s) -> String.lowercase_ascii s
          | Some _ -> raise (Input_error ("invalid_expected", "expected.wots_pk must be a string"))
          | None ->
              match assoc_opt "pk" exp with
              | Some (`String s) -> String.lowercase_ascii s
              | Some _ -> raise (Input_error ("invalid_expected", "expected.pk must be a string"))
              | None -> String.lowercase_ascii (req_str "public_key" exp)
        in
        if pk <> want_pk then
          verdict ~actual:(`String pk) ~category:"unexpected" "fail" "wots_c_pk_mismatch"
        else
          let r4_sig_opt =
            match assoc_opt "signature_8byte" exp with
            | Some (`String s) -> Some (String.lowercase_ascii s)
            | Some _ -> raise (Input_error ("invalid_expected", "signature_8byte must be string"))
            | None ->
                match assoc_opt "signature_8b" exp with
                | Some (`String s) -> Some (String.lowercase_ascii s)
                | Some _ -> raise (Input_error ("invalid_expected", "signature_8b must be string"))
                | None ->
                    match assoc_opt "signature_pad8" exp with
                    | Some (`String s) -> Some (String.lowercase_ascii s)
                    | Some _ -> raise (Input_error ("invalid_expected", "signature_pad8 must be string"))
                    | None -> opt_str "signature" exp |> Option.map String.lowercase_ascii
          in
          let exp_ctr_opt =
            match assoc_opt "counter_8b" exp with
            | None -> None
            | Some (`Int c8) -> Some c8
            | Some _ -> raise (Input_error ("invalid_expected", "counter_8b must be an integer"))
          in
          let matches_r4 =
            match r4_sig_opt, exp_ctr_opt with
            | Some s, Some c8 -> sig_hex = s && ctr = c8
            | Some s, None -> sig_hex = s
            | None, Some c8 -> ctr = c8
            | None, None -> raise (Input_error ("invalid_expected", "missing expected R4 signature or counter_8b"))
          in
          if matches_r4 then
            verdict ~actual:(`String sig_hex) ~category:"exact_match" "pass" "exact_match"
          else
            (* B05: Non-circular independent pad-8 verification! *)
            let pad8_matches_exp =
              match pad8_wots_c_sign dig sk pk_seed nh ni bal td with
              | None -> false
              | Some s8_bs ->
                  let s8_hex = hex_of_bytes s8_bs in
                  let s8_ctr = match s8_bs with b0 :: b1 :: _ -> (Z.int_of_big_int b0 lsl 8) lor (Z.int_of_big_int b1) | _ -> -1 in
                  match r4_sig_opt with
                  | Some s -> s8_hex = s
                  | None ->
                      match assoc_opt "counter_8b" exp with
                      | Some (`Int c8) -> s8_ctr = c8
                      | _ -> false
            in
            let legacy_pad4_ok =
              match opt_str "legacy_4byte_signature" exp with
              | Some s -> String.lowercase_ascii s = sig_hex
              | None ->
                  match assoc_opt "counter_4b" exp with
                  | Some (`Int c4) -> ctr = c4
                  | _ ->
                      match assoc_opt "counter_pad4_legacy" exp with
                      | Some (`Int c4) -> ctr = c4
                      | _ -> true
            in
            if pad8_matches_exp && legacy_pad4_ok then
              verdict ~actual:(`Assoc [("pk_match", `Bool true); ("self_verify", `Bool true); ("pad4_counter", `Int ctr)])
                ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
            else
              verdict ~actual:(`Assoc [("pk_match", `Bool true); ("pad4_counter", `Int ctr); ("pad8_matches_exp", `Bool pad8_matches_exp)])
                ~category:"unexpected" "fail" "unexpected_mismatch"

  | CV_WotsCDualRec { g_res; m_res; g_sig; m_sig; dig; pk_seed; nh; ni } ->
      (* B06: Compare ACTUAL recovered key against validated expected_pk (NOT Option.is_some)! *)
      let expected_pk = String.lowercase_ascii (req_str "expected_pk" exp) in
      let _ = bytes_of_hex_exact ~label:"expected_pk" ~expected:16 expected_pk in
      let want_g = req_bool_strict "genuine_c2_matches_pk" exp in
      let want_m = req_bool_strict "mutated_c2_matches_pk" exp in
      let g_match = (g_res = Some expected_pk) in
      let m_match = (m_res = Some expected_pk) in
      if g_match = want_g && m_match = want_m then
        verdict ~actual:(`Assoc [("genuine_c2_matches_pk", `Bool g_match); ("mutated_c2_matches_pk", `Bool m_match)])
          ~category:"exact_match" "pass" "exact_match"
      else
        (* B05: Independently verify pad-8 reproduces expected matches before attributing! *)
        let g8_match = Option.map hex_of_bytes (pad8_wots_c_pubkey_from_sig g_sig dig pk_seed nh ni) = Some expected_pk in
        let m8_match = Option.map hex_of_bytes (pad8_wots_c_pubkey_from_sig m_sig dig pk_seed nh ni) = Some expected_pk in
        if g8_match = want_g && m8_match = want_m then
          verdict ~actual:(`Assoc [("genuine_c2_matches_pk", `Bool g_match); ("mutated_c2_matches_pk", `Bool m_match)])
            ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
        else
          verdict ~actual:(`Assoc [("genuine_c2_matches_pk", `Bool g_match); ("mutated_c2_matches_pk", `Bool m_match)])
            ~category:"unexpected" "fail" "unexpected_mismatch"

  | CV_WotsCSingleRec { res; wrapper_stub_reject; dig; pk_seed; nh; ni; sig_ } ->
      let got_ok = Option.is_some res in
      let act_j = match res with Some h -> `String h | None -> `Null in
      let explain_pad8 want_fn =
        if wrapper_stub_reject then false
        else
          let p8 = Option.map hex_of_bytes (pad8_wots_c_pubkey_from_sig sig_ dig pk_seed nh ni) in
          want_fn p8
      in
      (match opt_bool_strict "recover_8byte_ok" exp with
       | Some want_ok ->
           let want_pk = opt_str "recovered_pk_8byte" exp |> Option.map String.lowercase_ascii in
           if got_ok = want_ok && res = want_pk then
             verdict ~actual:act_j ~category:"exact_match" "pass" "exact_match"
           else if explain_pad8 (fun p8 -> Option.is_some p8 = want_ok && p8 = want_pk) then
             verdict ~actual:act_j ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
           else
             verdict ~actual:act_j ~category:"unexpected" "fail" "unexpected_mismatch"
       | None ->
           match opt_bool_strict "accepted" exp with
           | Some want_ok ->
               let want_pk = opt_str "recovered_pk" exp |> Option.map String.lowercase_ascii in
               if got_ok = want_ok && res = want_pk then
                 verdict ~actual:act_j ~category:"exact_match" "pass" "exact_match"
               else if explain_pad8 (fun p8 -> Option.is_some p8 = want_ok && p8 = want_pk) then
                 verdict ~actual:act_j ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
               else
                 verdict ~actual:act_j ~category:"unexpected" "fail" "unexpected_mismatch"
           | None ->
               match assoc_opt "result" exp with
               | Some want_j ->
                   let want_hex =
                     match want_j with
                     | `String "none" | `String "reject" | `Null -> None
                     | `String s ->
                         let _ = bytes_of_hex_exact ~label:"result" ~expected:16 s in
                         Some (String.lowercase_ascii s)
                     | _ -> raise (Input_error ("invalid_expected", "expected.result must be 16B hex, reject, or none"))
                   in
                   if res = want_hex then
                     verdict ~actual:act_j ~category:"exact_match" "pass" "exact_match"
                   else if explain_pad8 (fun p8 -> p8 = want_hex) then
                     verdict ~actual:act_j ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
                   else
                     verdict ~actual:act_j ~category:"unexpected" "fail" "unexpected_mismatch"
               | None ->
                   let want_rej = opt_bool_strict "rejected" exp |> Option.value ~default:false in
                   let want_match = opt_bool_strict "matches_pk" exp in
                   if want_rej then
                     if not got_ok then
                       let cat = if wrapper_stub_reject then "wrapper_invalid_width_reject" else "exact_match" in
                       let det = if wrapper_stub_reject then "wrapper_invalid_width_reject" else "exact_match" in
                       verdict ~actual:`Null ~category:cat "pass" det
                     else if explain_pad8 Option.is_none then
                       verdict ~actual:act_j ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
                     else
                       verdict ~actual:act_j ~category:"unexpected" "fail" "unexpected_mismatch"
                   else if want_match = Some false then
                     (* B06: Require validated 16B expected_pk — NO vacuous <> None! *)
                     let exp_pk = String.lowercase_ascii (req_str "expected_pk" exp) in
                     let _ = bytes_of_hex_exact ~label:"expected_pk" ~expected:16 exp_pk in
                     if got_ok && res <> Some exp_pk then
                       verdict ~actual:act_j ~category:"exact_match" "pass" "exact_match"
                     else if explain_pad8 (fun p8 -> Option.is_some p8 && p8 <> Some exp_pk) then
                       verdict ~actual:act_j ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
                     else
                       verdict ~actual:act_j ~category:"unexpected" "fail" "unexpected_mismatch"
                   else
                     let want_pk = String.lowercase_ascii (req_str "wots_pk" exp) in
                     let _ = bytes_of_hex_exact ~label:"wots_pk" ~expected:16 want_pk in
                     if res = Some want_pk then
                       verdict ~actual:act_j ~category:"exact_match" "pass" "exact_match"
                     else if explain_pad8 (fun p8 -> p8 = Some want_pk) then
                       verdict ~actual:act_j ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
                     else
                       verdict ~actual:act_j ~category:"unexpected" "fail" "unexpected_mismatch")

  | CV_Keygen { res; totalized_bad_shape; depth_guard_case; resource_guard; deferred } ->
      if deferred then
        verdict ~category:"deferred" "skip" "deferred_balanced_d12_keygen"
      else if resource_guard then
        (* B08: Report honestly as pre-execution resource guard skip, NOT synthetic timeout! *)
        verdict ~category:"resource_guard" "skip" "resource_guard_unbounded_balanced_depth"
      else
        (match opt_bool_strict "ok" exp with
         | Some want_ok ->
             (match res, want_ok with
              | Some (sk_h, pk_h, ext_pk_h), true ->
                  let want_sk = String.lowercase_ascii (req_str "seckey" exp) in
                  let want_pk = String.lowercase_ascii (req_str "pubkey" exp) in
                  if sk_h = want_sk && pk_h = want_pk && ext_pk_h = want_pk then
                    verdict ~actual:(`String pk_h) ~category:"exact_match" "pass" "exact_match"
                  else
                    verdict ~actual:(`String pk_h) ~category:"unexpected" "fail" "keygen_bytes_mismatch"
              | None, false ->
                  let cat = if totalized_bad_shape then "totalized" else "exact_match" in
                  verdict ~actual:`Null ~category:cat "pass" "exact_match"
              | _ ->
                  verdict ~category:"unexpected" "fail" "keygen_status_mismatch")
         | None ->
             let bip_ok = req_bool_strict "bip_r4_ok" exp in
             let got_ok = Option.is_some res in
             if got_ok = bip_ok then
               let cat = if totalized_bad_shape then "totalized" else "exact_match" in
               verdict ~actual:(`Bool got_ok) ~category:cat "pass" "exact_match"
             else if depth_guard_case then
               verdict ~actual:(`Bool got_ok) ~category:"window_delta" "fail" "keygen_depth_guard_delta"
             else
               verdict ~actual:(`Bool got_ok) ~category:"unexpected" "fail" "unexpected_mismatch")

  | CV_SignVerify { sig_opt; self_ok; used_stateful; msg; ctx; sk; pk; ctr; input_ref_sig } ->
      (match sig_opt with
       | None -> verdict ~category:"unexpected" "fail" "shrincs_sign_returned_none"
       | Some got_sig_bs ->
           let got_sig = hex_of_bytes got_sig_bs in
           if not self_ok then
             verdict ~category:"unexpected" "fail" "shrincs_sign_self_verify_failed"
           else
             let want_valid_opt = opt_bool_strict "valid" exp in
             let want_sig_opt =
               match opt_str "signature" exp with
               | Some s -> Some (String.lowercase_ascii s)
               | None -> input_ref_sig
             in
             (match want_sig_opt with
              | None ->
                  (* B07: No reference signature — NEVER label roundtrip as exact_match! *)
                  let want_valid = req_bool_strict "valid" exp in
                  if self_ok = want_valid then
                    verdict ~actual:(`Bool self_ok) ~category:"roundtrip_only" "pass" "roundtrip_valid"
                  else
                    verdict ~actual:(`Bool self_ok) ~category:"unexpected" "fail" "unexpected_mismatch"
              | Some want_sig ->
                  let valid_ok = match want_valid_opt with Some wv -> self_ok = wv | None -> true in
                  if valid_ok && got_sig = want_sig then
                    verdict ~category:"exact_match" "pass" "exact_match"
                  else if valid_ok && used_stateful then
                    let lh_i = match got_sig_bs with ind :: _ -> Z.int_of_big_int ind | [] -> 255 in
                    let ld = 255 - lh_i in
                    let idx_sz = (min ld 64 + 7) / 8 in
                    let got_auth = drop (17 + idx_sz + 514) got_sig_bs in
                    if pad8_shrincs_sf_sign_matches_sig ~msg ~ctx ~sk ~pk ~ctr ~got_auth ~want_sig_hex:want_sig then
                      verdict ~category:"window_delta" "fail" "h_grind_pad_4_vs_8"
                    else
                      verdict ~category:"unexpected" "fail" "unexpected_mismatch"
                  else
                    verdict ~category:"unexpected" "fail" "unexpected_mismatch"))

  | CV_RawResult raw_j ->
      (* B03: Unified comparison for every direct Shrincs.spec op invoked via one-shot *)
      let status = match assoc_opt "status" raw_j with Some (`String s) -> s | _ -> "error" in
      if status = "error" then
        let code = match assoc_opt "code" raw_j with Some (`String s) -> s | _ -> "error" in
        let diag = match assoc_opt "detail" raw_j with Some (`String s) -> s | _ -> "" in
        if code = "resource_guard_unbounded_balanced_depth" then
          verdict ~category:"resource_guard" ~diagnostic:diag "skip" code
        else
          verdict ~category:"unexpected" "fail" (code ^ ": " ^ diag)
      else if status = "none" then
        let exp_is_none =
          match exp with
          | `Null | `String "none" -> true
          | `Assoc _ ->
              (match assoc_opt "value" exp, assoc_opt "result" exp with
               | Some `Null, _ | _, Some (`String "none") | _, Some `Null -> true
               | _ -> false)
          | _ -> false
        in
        if exp_is_none then verdict ~actual:`Null ~category:"exact_match" "pass" "exact_match"
        else verdict ~actual:`Null ~category:"unexpected" "fail" "unexpected_mismatch"
      else
        match assoc_opt "valid" raw_j with
        | Some (`Bool got_v) ->
            let want_v =
              match exp with
              | `Bool b -> b
              | `Assoc _ -> req_bool_strict "valid" exp
              | _ -> raise (Input_error ("invalid_expected", "expected bool or {valid: bool}"))
            in
            if got_v = want_v then verdict ~actual:(`Bool got_v) ~category:"exact_match" "pass" "exact_match"
            else verdict ~actual:(`Bool got_v) ~category:"unexpected" "fail" "unexpected_mismatch"
        | _ ->
            let got_val = assoc_req "value" raw_j in
            let want_val =
              match exp with
              | `Assoc kvs ->
                  (match List.assoc_opt "value" kvs with
                   | Some v -> v
                   | None -> match List.assoc_opt "output" kvs with Some v -> v | None -> exp)
              | v -> v
            in
            if J.equal got_val want_val then
              verdict ~actual:got_val ~category:"exact_match" "pass" "exact_match"
            else
              verdict ~actual:got_val ~category:"unexpected" "fail" "unexpected_mismatch"

let eval_vector (vec : J.t) (keys_j : J.t) : J.t =
  let keys = validate_keys keys_j in
  let vid = match assoc_opt "id" vec with Some (`String s) -> s | _ -> "" in
  let op =
    match assoc_opt "op" vec, assoc_opt "function" vec with
    | Some (`String o), Some (`String f) when o <> f ->
        raise (Input_error ("conflicting_op", Printf.sprintf "op=%s != function=%s" o f))
    | Some (`String o), _ -> o
    | None, Some (`String f) -> f
    | _ -> raise (Input_error ("missing_op", "vector missing op/function"))
  in
  if not (is_valid_op op) then
    raise (Input_error ("invalid_op", "invalid op name: " ^ op));
  let inp_raw =
    match assoc_req "input" vec with
    | `Assoc _ as o -> o
    | _ -> raise (Input_error ("invalid_input", "vector.input must be an object"))
  in
  let inp = resolve_key_fields ~op inp_raw keys in
  (* Phase 1: execute strictly from (op, vid, inp) — expected is NOT passed! *)
  let computed = compute_vector ~op ~vid ~inp in
  (* Phase 2: only now read expected and adjudicate *)
  let exp = assoc_req "expected" vec in
  adjudicate_vector ~op ~computed ~exp

let capabilities_json () =
  `Assoc [
    ("schema", `String "shrincs-adapter-capabilities/1");
    ("adapter", `String "ADP-000001");
    ("pin", `String pin_id);
    ("repo", `String repo_name);
    ("branch", `String branch_name);
    ("commit", `String commit_sha);
    ("bip_window", `String bip_window);
    ("extracted_module", `String "ShrincsExt.{sha256_ext,spec_ext}");
    ("h_grind_pad_bytes", `Int 4);
    ("wots_c_prf_shape_type", `String "bool");
    ("execution_backend", `String "ocaml-extracted");
    ("spotcheck_script", `String "crosstest/adapters/ADP-000001/vm_spotcheck.py");
    ("sha256_backend", `String !sha256_backend_name);
    ("keys_map_supported", `Bool true);
    ("operations", `List (List.map (fun s -> `String s) direct_spec_ops));
    ("one_shot_ops", `List (List.map (fun s -> `String s) all_supported_ops));
    ("raw_ndjson_ops", `List (List.map (fun s -> `String s) direct_spec_ops));
  ]

let handle_one_shot (req : J.t) : J.t =
  try
    let fmt = req_str "format" req in
    if fmt <> vector_format then
      raise (Input_error ("invalid_format", Printf.sprintf "expected %s, got %s" vector_format fmt));
    let vec = assoc_req "vector" req in
    let keys = match assoc_opt "keys" req with Some k -> k | None -> `Assoc [] in
    eval_vector vec keys
  with
  | Skip_row (code, diag) -> verdict ~diagnostic:diag "skip" code
  | Input_error (code, d) -> verdict "fail" (code ^ ": " ^ d)
  | exn -> verdict "fail" ("internal_error: " ^ Printexc.to_string exn)

let handle_ndjson_line (req : J.t) : J.t =
  try
    match assoc_opt "vector" req with
    | Some _ -> handle_one_shot req
    | None ->
        let op = req_str "op" req in
        if not (is_valid_op op) then
          raise (Input_error ("invalid_op", "invalid op name: " ^ op));
        let keys = match assoc_opt "keys" req with Some k -> validate_keys k | None -> [] in
        let inp = resolve_key_fields ~op (assoc_req "input" req) keys in
        eval_raw_op op inp
  with
  | Skip_row (code, diag) ->
      `Assoc [("status", `String "error"); ("code", `String code); ("detail", `String diag)]
  | Input_error (code, d) ->
      `Assoc [("status", `String "error"); ("code", `String code); ("detail", `String d)]
  | exn ->
      `Assoc [("status", `String "error"); ("code", `String "internal_error"); ("detail", `String (Printexc.to_string exn))]

let run_self_test () =
  let messages = [
    "";
    "abc";
    String.make 55 'a';
    String.make 56 'a';
    String.make 64 'b';
    String.make 119 'c';
    String.make 200 'd';
  ] in
  let sha_ok = ref true in
  let sha_checked = ref 0 in
  List.iter (fun s ->
    let bs = List.init (String.length s) (fun i -> z_of_int (Char.code s.[i])) in
    let native_h = hex_of_bytes (Sha_hook.sha256_native_big_int bs) in
    let rocq_h = hex_of_bytes (Shrincs_spec.ext_sha256_rocq bs) in
    incr sha_checked;
    if native_h <> rocq_h then sha_ok := false
  ) messages;
  let ls_0000 = Shrincs_spec.ext_shrincs_sf_leaf_select [z_zero; z_zero] (Some z_zero) in
  let ls_0208 = Shrincs_spec.ext_shrincs_sf_leaf_select [z_of_int 2; z_of_int 8] (Some z_zero) in
  let ls_0001 = Shrincs_spec.ext_shrincs_sf_leaf_select [z_zero; z_one] (Some z_zero) in
  let ls_0101 = Shrincs_spec.ext_shrincs_sf_leaf_select [z_one; z_one] (Some z_one) in
  let leaf_ok =
    ls_0000 = None &&
    ls_0208 = None &&
    (match ls_0001 with Some (li, lh) -> Z.eq_big_int li z_one && Z.eq_big_int lh (z_of_int 254) | None -> false) &&
    (match ls_0101 with Some (li, lh) -> Z.eq_big_int li z_one && Z.eq_big_int lh (z_of_int 254) | None -> false)
  in
  let (c0_next, c0_leaf) = Shrincs_spec.ext_shrincs_sf_consume [z_zero; z_one] (Some z_zero) in
  let (c1_next, c1_leaf) = Shrincs_spec.ext_shrincs_sf_consume [z_zero; z_one] (Some z_one) in
  let (c2_next, c2_leaf) = Shrincs_spec.ext_shrincs_sf_consume [z_zero; z_one] (Some (z_of_int 2)) in
  let (cmax_next, cmax_leaf) = Shrincs_spec.ext_shrincs_sf_consume [z_zero; z_of_int 255] (Some z_u64_max) in
  let consume_ok =
    (match c0_next, c0_leaf with Some n, Some (li, lh) -> Z.eq_big_int n z_one && Z.eq_big_int li z_one && Z.eq_big_int lh (z_of_int 254) | _ -> false) &&
    (match c1_next, c1_leaf with None, Some (li, lh) -> Z.eq_big_int li z_zero && Z.eq_big_int lh (z_of_int 254) | _ -> false) &&
    c2_next = None && c2_leaf = None &&
    cmax_next = None && cmax_leaf = None
  in
  let ok = !sha_ok && leaf_ok && consume_ok in
  print_endline (J.to_string (`Assoc [
    ("schema", `String "shrincs-adapter-selftest/1");
    ("ok", `Bool ok);
    ("extracted_module", `String "ShrincsExt.{sha256_ext,spec_ext}");
    ("sha256_native_vs_sha256_ext_checked", `Int !sha_checked);
    ("sha256_native_vs_sha256_ext_ok", `Bool !sha_ok);
    ("leaf_select_boundaries_ok", `Bool leaf_ok);
    ("shrincs_sf_consume_ok", `Bool consume_ok);
  ]));
  exit (if ok then 0 else 1)

let () =
  let mode_caps = ref false in
  let mode_ndjson = ref false in
  let mode_selftest = ref false in
  (match Sys.getenv_opt "SHRINCS_ADAPTER_SLOW" with
   | Some ("1" | "true" | "yes") -> slow_mode := true
   | _ -> ());
  (match Sys.getenv_opt "SHRINCS_ALLOW_UNBOUNDED_DEPTH" with
   | Some ("1" | "true" | "yes") -> allow_unbounded_depth := true
   | _ -> ());
  (match Sys.getenv_opt "SHRINCS_SHA256_BACKEND" with
   | Some "extracted" ->
       Sha_hook.backend := Shrincs_spec.ext_sha256_rocq;
       sha256_backend_name := "extracted"
   | _ -> ());
  let args = Array.to_list Sys.argv |> List.tl in
  let rec parse = function
    | [] -> ()
    | "--capabilities" :: rest -> mode_caps := true; parse rest
    | "--ndjson" :: rest -> mode_ndjson := true; parse rest
    | "--self-test" :: rest -> mode_selftest := true; parse rest
    | "--slow" :: rest -> slow_mode := true; parse rest
    | "--allow-unbounded-depth" :: rest -> allow_unbounded_depth := true; parse rest
    | "--sha256-backend=extracted" :: rest | "--sha256-backend" :: "extracted" :: rest ->
        Sha_hook.backend := Shrincs_spec.ext_sha256_rocq;
        sha256_backend_name := "extracted";
        parse rest
    | "--sha256-backend=native" :: rest | "--sha256-backend" :: "native" :: rest ->
        Sha_hook.backend := Sha_hook.sha256_native_big_int;
        sha256_backend_name := "native";
        parse rest
    | other :: _ ->
        prerr_endline ("unknown flag: " ^ other);
        exit 2
  in
  parse args;
  if !mode_caps then (
    print_endline (J.to_string (capabilities_json ()));
    exit 0
  );
  if !mode_selftest then run_self_test ();
  if !mode_ndjson then (
    try
      while true do
        let line = String.trim (input_line stdin) in
        if line <> "" then (
          let out =
            try handle_ndjson_line (J.from_string line)
            with Yojson.Json_error msg ->
              `Assoc [("status", `String "error"); ("code", `String "invalid_json"); ("detail", `String msg)]
          in
          print_endline (J.to_string out);
          flush stdout
        )
      done
    with End_of_file -> exit 0
  ) else (
    let buf = Buffer.create 4096 in
    (try
       while true do
         Buffer.add_string buf (input_line stdin);
         Buffer.add_char buf '\n'
       done
     with End_of_file -> ());
    let raw = String.trim (Buffer.contents buf) in
    let out =
      if raw = "" then verdict "fail" "invalid_json: empty stdin"
      else
        try handle_one_shot (J.from_string raw)
        with Yojson.Json_error msg -> verdict "fail" ("invalid_json: " ^ msg)
    in
    print_endline (J.to_string out);
    exit 0
  )
