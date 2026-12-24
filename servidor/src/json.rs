//! JSON mínimo: lo justo para JSON-RPC. Los números se guardan como texto; el crate
//! probado `json_rt` los valida y los convierte a enteros de punto fijo, así no entra
//! ningún float al programa.

pub enum Json {
    Nulo,
    Logico(bool),
    Numero(String),
    Texto(String),
    Lista(Vec<Json>),
    Objeto(Vec<(String, Json)>),
}

/// Profundidad máxima de anidación. En Rattle un desborde de pila mata el
/// proceso, así que un mensaje malicioso no debe poder recursar sin límite.
const PROFUNDIDAD_MAX: u32 = 32;

pub fn analizar(texto: &str) -> Option<Json> {
    let mut lector = Lector { bytes: texto.as_bytes(), pos: 0 };
    let valor = lector.valor(0)?;
    lector.espacios();
    if lector.pos == lector.bytes.len() {
        Some(valor)
    } else {
        None
    }
}

impl Json {
    pub fn campo(&self, clave: &str) -> Option<&Json> {
        match self {
            Json::Objeto(pares) => {
                for (k, v) in pares.iter() {
                    if k.as_str() == clave {
                        return Some(v);
                    }
                }
                None
            }
            _ => None,
        }
    }

    pub fn texto(&self) -> Option<&str> {
        match self {
            Json::Texto(t) => Some(t.as_str()),
            _ => None,
        }
    }

    /// Acepta un número JSON o un texto con número ("0.013"), como lo mande el cliente.
    pub fn numero(&self) -> Option<&str> {
        match self {
            Json::Numero(t) => Some(t.as_str()),
            Json::Texto(t) => Some(t.as_str()),
            _ => None,
        }
    }

    /// Vuelve a escribir el valor (para devolver el `id` tal como llegó).
    pub fn escribir(&self) -> String {
        match self {
            Json::Nulo => String::from("null"),
            Json::Logico(true) => String::from("true"),
            Json::Logico(false) => String::from("false"),
            Json::Numero(t) => t.clone(),
            Json::Texto(t) => entre_comillas(t),
            Json::Lista(items) => {
                let mut s = String::from("[");
                for (i, item) in items.iter().enumerate() {
                    if i > 0 {
                        s.push(',');
                    }
                    s.push_str(&item.escribir());
                }
                s.push(']');
                s
            }
            Json::Objeto(pares) => {
                let mut s = String::from("{");
                for (i, (k, v)) in pares.iter().enumerate() {
                    if i > 0 {
                        s.push(',');
                    }
                    s.push_str(&entre_comillas(k));
                    s.push(':');
                    s.push_str(&v.escribir());
                }
                s.push('}');
                s
            }
        }
    }
}

/// Texto JSON con comillas y escapes.
pub fn entre_comillas(t: &str) -> String {
    let mut s = String::from("\"");
    for c in t.chars() {
        match c {
            '"' => s.push_str("\\\""),
            '\\' => s.push_str("\\\\"),
            '\n' => s.push_str("\\n"),
            '\r' => s.push_str("\\r"),
            '\t' => s.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                s.push_str("\\u00");
                s.push(hex((c as u32) / 16));
                s.push(hex((c as u32) % 16));
            }
            c => s.push(c),
        }
    }
    s.push('"');
    s
}

fn hex(d: u32) -> char {
    let digitos = b"0123456789abcdef";
    digitos[(d % 16) as usize] as char
}

struct Lector<'a> {
    bytes: &'a [u8],
    pos: usize,
}

impl<'a> Lector<'a> {
    fn mirar(&self) -> Option<u8> {
        if self.pos < self.bytes.len() {
            Some(self.bytes[self.pos])
        } else {
            None
        }
    }

    fn espacios(&mut self) {
        while let Some(b) = self.mirar() {
            if b == b' ' || b == b'\n' || b == b'\r' || b == b'\t' {
                self.pos += 1;
            } else {
                break;
            }
        }
    }

    fn literal(&mut self, palabra: &[u8]) -> Option<()> {
        let fin = self.pos.checked_add(palabra.len())?;
        if fin <= self.bytes.len() && &self.bytes[self.pos..fin] == palabra {
            self.pos = fin;
            Some(())
        } else {
            None
        }
    }

    fn valor(&mut self, profundidad: u32) -> Option<Json> {
        if profundidad > PROFUNDIDAD_MAX {
            return None;
        }
        self.espacios();
        match self.mirar()? {
            b'n' => self.literal(b"null").map(|_| Json::Nulo),
            b't' => self.literal(b"true").map(|_| Json::Logico(true)),
            b'f' => self.literal(b"false").map(|_| Json::Logico(false)),
            b'"' => self.cadena().map(Json::Texto),
            b'[' => self.lista(profundidad),
            b'{' => self.objeto(profundidad),
            _ => self.numero(),
        }
    }

    fn numero(&mut self) -> Option<Json> {
        let inicio = self.pos;
        while let Some(b) = self.mirar() {
            if json_rt::es_cifra(b) || b == b'-' || b == b'+' || b == b'.' || b == b'e' || b == b'E' {
                self.pos += 1;
            } else {
                break;
            }
        }
        if self.pos == inicio || !json_rt::numero_valido(&self.bytes[inicio..self.pos]) {
            return None;
        }
        let texto = core::str::from_utf8(&self.bytes[inicio..self.pos]).ok()?;
        Some(Json::Numero(String::from(texto)))
    }

    fn cadena(&mut self) -> Option<String> {
        self.pos += 1; // comilla de apertura
        let mut crudo: Vec<u8> = Vec::new();
        loop {
            let b = self.mirar()?;
            self.pos += 1;
            match b {
                b'"' => break,
                b'\\' => {
                    let e = self.mirar()?;
                    self.pos += 1;
                    match e {
                        b'"' => crudo.push(b'"'),
                        b'\\' => crudo.push(b'\\'),
                        b'/' => crudo.push(b'/'),
                        b'b' => crudo.push(8),
                        b'f' => crudo.push(12),
                        b'n' => crudo.push(b'\n'),
                        b'r' => crudo.push(b'\r'),
                        b't' => crudo.push(b'\t'),
                        b'u' => {
                            let codigo = self.cuatro_hex()?;
                            // Los pares sustitutos no hacen falta aquí: se cambian por U+FFFD.
                            let c = char::from_u32(codigo).unwrap_or('\u{FFFD}');
                            let mut buf = [0u8; 4];
                            crudo.extend_from_slice(c.encode_utf8(&mut buf).as_bytes());
                        }
                        _ => return None,
                    }
                }
                b if b < 0x20 => return None,
                b => crudo.push(b),
            }
        }
        String::from_utf8(crudo).ok()
    }

    fn cuatro_hex(&mut self) -> Option<u32> {
        let mut codigo: u32 = 0;
        for _ in 0..4 {
            let b = self.mirar()?;
            self.pos += 1;
            let d = match b {
                b'0'..=b'9' => (b - b'0') as u32,
                b'a'..=b'f' => (b - b'a') as u32 + 10,
                b'A'..=b'F' => (b - b'A') as u32 + 10,
                _ => return None,
            };
            codigo = codigo * 16 + d;
        }
        Some(codigo)
    }

    fn lista(&mut self, profundidad: u32) -> Option<Json> {
        self.pos += 1;
        let mut items = Vec::new();
        self.espacios();
        if self.mirar()? == b']' {
            self.pos += 1;
            return Some(Json::Lista(items));
        }
        loop {
            items.push(self.valor(profundidad + 1)?);
            self.espacios();
            match self.mirar()? {
                b',' => self.pos += 1,
                b']' => {
                    self.pos += 1;
                    return Some(Json::Lista(items));
                }
                _ => return None,
            }
        }
    }

    fn objeto(&mut self, profundidad: u32) -> Option<Json> {
        self.pos += 1;
        let mut pares = Vec::new();
        self.espacios();
        if self.mirar()? == b'}' {
            self.pos += 1;
            return Some(Json::Objeto(pares));
        }
        loop {
            self.espacios();
            if self.mirar()? != b'"' {
                return None;
            }
            let clave = self.cadena()?;
            self.espacios();
            if self.mirar()? != b':' {
                return None;
            }
            self.pos += 1;
            let valor = self.valor(profundidad + 1)?;
            pares.push((clave, valor));
            self.espacios();
            match self.mirar()? {
                b',' => self.pos += 1,
                b'}' => {
                    self.pos += 1;
                    return Some(Json::Objeto(pares));
                }
                _ => return None,
            }
        }
    }
}
