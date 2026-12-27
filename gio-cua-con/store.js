// Kho dữ liệu dùng chung: mỗi mục là một tài liệu riêng tư của người đang xem.
// Không có kho mạng thì lưu tạm trong trình duyệt của máy này.
const Store = {
  items: new Map(), mode: "loading", col: null, chain: {},
  async init(key, onChange, onMode) {
    this.key = key; this.onChange = onChange;
    const mode = m => { this.mode = m; onMode(m); };
    const slow = setTimeout(() => { if (this.mode === "loading") onMode("slow"); }, 10000);
    let db = null, id = null;
    try {
      const c = window.claude;
      if (c && c.use) {
        const [d, u] = await Promise.all([c.use("db"), c.use("user")]);
        db = d; id = u ? await u.id() : null;
      }
    } catch (e) {}
    if (db && id) {
      this.col = db.collection("data/users/" + id);
      this.col.onSnapshot(s => {
        this.items = new Map(s.docs.map(d => [d.id, d.data()]));
        if (!s.metadata.fromCache && this.mode !== "cloud") { clearTimeout(slow); mode("cloud"); }
        onChange();
      }, () => { clearTimeout(slow); mode("error"); });
    } else {
      clearTimeout(slow);
      try { this.items = new Map(Object.entries(JSON.parse(localStorage.getItem(key) || "{}"))); } catch (e) {}
      mode("local"); onChange();
    }
  },
  get ok() { return this.mode === "cloud" || this.mode === "local"; },
  write(id, data) {
    if (!this.ok) return Promise.resolve(false);
    if (data) this.items.set(id, data); else this.items.delete(id);
    if (this.mode === "local") {
      let ok = true;
      try { localStorage.setItem(this.key, JSON.stringify(Object.fromEntries(this.items))); } catch (e) { ok = false; }
      this.onChange(); return Promise.resolve(ok);
    }
    this.onChange();
    const ref = this.col.doc(id);
    const run = async () => {
      for (let i = 0; i < 2; i++) {
        try { await (data ? ref.set(data) : ref.delete()); return true; }
        catch (e) { if (e.code !== "unavailable" || i) return false; await new Promise(r => setTimeout(r, 600 + Math.random() * 600)); }
      }
    };
    return this.chain[id] = (this.chain[id] || Promise.resolve()).then(run);
  }
};
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";");
const ymd = d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
const parseD = s => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); };
const addD = (s, n) => { const d = parseD(s); d.setDate(d.getDate() + n); return ymd(d); };
