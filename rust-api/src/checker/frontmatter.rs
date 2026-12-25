//! Front matter and YAML. Mirrors checker/src/frontmatter.ts.
//! `yaml` replaces both parsers of the TypeScript: Bun's, and the `yaml` package where Bun's is too lenient.
use super::yaml::{self, NonFinite};
use serde_json::Value;

/// `FORBIDDEN_CHARS`: control, invisible and bidirectional characters.
pub fn has_forbidden_chars(text: &str) -> bool {
    // The set above, by byte: ASCII is checked directly, and the rest in their only possible UTF-8 form.
    let bytes = text.as_bytes();
    let mut i = 0;
    while i < bytes.len() {
        let b = bytes[i];
        if b < 0x80 {
            if b < 0x20 && !matches!(b, b'\t' | b'\n' | b'\r') || b == 0x7F {
                return true;
            }
        } else if let Some(rest) = bytes.get(i..i + 3) {
            match rest {
                [0xE2, 0x80, 0x8B..=0x8F] | [0xE2, 0x80, 0xAA..=0xAE] | [0xE2, 0x81, 0xA0..=0xA4] | [0xE2, 0x81, 0xA6..=0xA9]
                | [0xEF, 0xBB, 0xBF] | [0xEF, 0xBF, 0xBE] | [0xEF, 0xBF, 0xBF] => return true,
                _ => {}
            }
        }
        i += 1;
    }
    false
}

/// A YAML document as JSON, with JavaScript's numbers.
pub fn parse_yaml(text: &str) -> Result<Value, String> {
    yaml::parse(text)
}

/// The front matter and the body of a record. Error texts name `path`.
pub fn parse_front_matter(text: &str, path: &str) -> Result<(Value, String), String> {
    parse_front_matter_marked(text, path).map(|(data, body, _)| (data, body))
}

/// `parse_front_matter` for a draft that is to be checked: also the `.nan` and `.inf` in it, which the data holds as null.
pub fn parse_front_matter_marked(text: &str, path: &str) -> Result<(Value, String, NonFinite), String> {
    let normal;
    let text = if text.as_bytes().contains(&b'\r') {
        normal = text.replace("\r\n", "\n").replace('\r', "\n");
        &normal
    } else {
        text
    };
    let rest = text.strip_prefix("---\n").ok_or_else(|| format!("{path}: missing front matter"))?;
    let (end, body_at) = closing_fence(rest).ok_or_else(|| format!("{path}: unterminated front matter"))?;
    if has_forbidden_chars(&rest[..end]) {
        return Err(format!("{path}: control or bidirectional characters in front matter"));
    }
    // With its line end, so that a block scalar on the last line keeps its final newline as in Bun's parser.
    let (data, non_finite) = yaml::parse_marked(&rest[..=end]).map_err(|e| format!("{path}: invalid YAML: {e}"))?;
    if !data.is_object() {
        return Err(format!("{path}: front matter is not a mapping"));
    }
    Ok((data, rest[body_at..].to_owned(), non_finite))
}

/// The closing `---` line, which may only be followed by blanks: where its line break starts, and where the body starts.
fn closing_fence(rest: &str) -> Option<(usize, usize)> {
    rest.match_indices("\n---").find_map(|(at, fence)| {
        let after = at + fence.len();
        let line = rest[after..].find('\n').map_or(&rest[after..], |i| &rest[after..after + i]);
        let next = (after + line.len() + 1).min(rest.len());
        line.bytes().all(|b| matches!(b, b' ' | b'\t')).then_some((at, next))
    })
}

#[cfg(test)]
mod tests {
    use super::has_forbidden_chars;

    /// The byte scan matches the code-point predicate for every Unicode scalar value, at any offset.
    #[test]
    fn forbidden_chars_match_code_points() {
        let by_chars = |text: &str| text.chars().any(|c| matches!(c,
            '\u{0}'..='\u{8}' | '\u{B}' | '\u{C}' | '\u{E}'..='\u{1F}' | '\u{7F}' | '\u{200B}'..='\u{200F}' | '\u{202A}'..='\u{202E}'
            | '\u{2060}'..='\u{2064}' | '\u{2066}'..='\u{2069}' | '\u{FEFF}' | '\u{FFFE}' | '\u{FFFF}'));
        let mut text = String::with_capacity(8);
        for c in 0..=0x10FFFF {
            let Some(ch) = char::from_u32(c) else { continue };
            for wrap in 0..3 {
                text.clear();
                if wrap >= 1 { text.push('a'); }
                text.push(ch);
                if wrap == 2 { text.push('b'); }
                assert_eq!(has_forbidden_chars(&text), by_chars(&text), "U+{c:04X} wrap {wrap}");
            }
        }
    }
}
