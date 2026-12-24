use std::sync::Mutex;
use std::sync::OnceLock;

static RULES: OnceLock<Mutex<Vec<String>>> = OnceLock::new();

fn rules() -> &'static Mutex<Vec<String>> {
    RULES.get_or_init(|| Mutex::new(Vec::new()))
}

#[no_mangle]
pub extern "C" fn acefox_init(ptr: *const u8, len: usize) -> i32 {
    if ptr.is_null() { return 0; }
    let bytes = unsafe { std::slice::from_raw_parts(ptr, len) };
    let text = match std::str::from_utf8(bytes) { Ok(t) => t, Err(_) => return 0 };
    let mut list = rules().lock().unwrap();
    list.clear();
    for line in text.lines() {
        let item = line.trim().trim_start_matches("*.").to_lowercase();
        if !item.is_empty() { list.push(item); }
    }
    list.len() as i32
}

fn extract_host(url: &str) -> String {
    let mut u = url.trim();
    if let Some(pos) = u.find("://") { u = &u[pos + 3..]; }
    let end = u.find(|c| c == '/' || c == '?' || c == '#' || c == ':').unwrap_or(u.len());
    let host = &u[..end];
    host.trim_start_matches('.').to_lowercase()
}

#[no_mangle]
pub extern "C" fn acefox_is_blocked(ptr: *const u8, len: usize) -> i32 {
    if ptr.is_null() { return 0; }
    let bytes = unsafe { std::slice::from_raw_parts(ptr, len) };
    let url = match std::str::from_utf8(bytes) { Ok(t) => t, Err(_) => return 0 };
    let host = extract_host(url);
    if host.is_empty() { return 0; }
    let list = rules().lock().unwrap();
    for rule in list.iter() {
        if host == *rule || host.ends_with(&format!(".{}", rule)) || host.contains(rule.as_str()) {
            return 1;
        }
    }
    0
}

#[no_mangle]
pub extern "C" fn acefox_version() -> u32 { 1 }
