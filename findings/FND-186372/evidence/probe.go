package main

import (
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"fmt"
	"math/big"
)

func try(name string, f func() bool) {
	defer func() {
		if r := recover(); r != nil {
			fmt.Println(name, "-> PANIC:", r)
		}
	}()
	fmt.Println(name, "->", f())
}

func main() {
	std := elliptic.P521()
	p := *std.Params() // copy: distinct *CurveParams, same constants
	custom := &p
	hash := make([]byte, 32)
	// signature from a genuine key on the standard curve, reused (r,s) values
	k, _ := ecdsa.GenerateKey(std, rand.Reader)
	sig, _ := ecdsa.SignASN1(rand.Reader, k, hash)
	fmt.Println("std sig len", len(sig))
	bad := func(c elliptic.Curve) *ecdsa.PublicKey {
		return &ecdsa.PublicKey{Curve: c, X: big.NewInt(1), Y: big.NewInt(2)}
	}
	try("std curve, off-curve key", func() bool { return ecdsa.VerifyASN1(bad(std), hash, sig) })
	try("custom copy, off-curve key", func() bool { return ecdsa.VerifyASN1(bad(custom), hash, sig) })
	// on-curve key on custom curve, own signature
	ck, err := ecdsa.GenerateKey(custom, rand.Reader)
	fmt.Println("custom keygen err:", err)
	cs, err := ecdsa.SignASN1(rand.Reader, ck, hash)
	fmt.Println("custom sign err:", err)
	try("custom copy, valid sig", func() bool { return ecdsa.VerifyASN1(&ck.PublicKey, hash, cs) })
	try("Verify nil r", func() bool { return ecdsa.Verify(&k.PublicKey, hash, nil, big.NewInt(1)) })
	try("Verify nil s", func() bool { return ecdsa.Verify(&k.PublicKey, hash, big.NewInt(1), nil) })
}
