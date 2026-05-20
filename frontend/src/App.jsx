// FakeGuard — Plateforme de détection de contenus nocifs · Mauritanie
// Application React principale — Design professionnel, 100% français

import { useState, useEffect, createContext, useContext, useCallback } from "react";

// ─────────────────────────────────────────────
// CONTEXTE AUTH
// ─────────────────────────────────────────────
const AuthContext = createContext(null);
export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth doit être utilisé dans AuthProvider");
  return ctx;
};

// ─────────────────────────────────────────────
// SERVICE API
// ─────────────────────────────────────────────
const API_BASE = "http://localhost:8000/api/v1";

const api = {
  token: null,
  setToken(t) { this.token = t; localStorage.setItem("fg_token", t); },
  clearToken() { this.token = null; localStorage.removeItem("fg_token"); localStorage.removeItem("fg_user"); },
  getToken() { return this.token || localStorage.getItem("fg_token"); },

  async request(method, path, body = null) {
    const headers = { "Content-Type": "application/json" };
    const token = this.getToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;
    const opts = { method, headers };
    if (body) opts.body = JSON.stringify(body);
    const res = await fetch(`${API_BASE}${path}`, opts);
    if (res.status === 401) { this.clearToken(); window.location.reload(); }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || data.detail || `Erreur ${res.status}`);
    return data;
  },

  get: (path) => api.request("GET", path),
  post: (path, body) => api.request("POST", path, body),
  put: (path, body) => api.request("PUT", path, body),
};

// ─────────────────────────────────────────────
// PALETTE & STYLES GLOBAUX
// ─────────────────────────────────────────────
const SIDEBAR_W = 232;

const C = {
  navy:    "#1A2B4B",
  navyDk:  "#0F1D36",
  ink:     "#0F172A",
  ink2:    "#1E293B",
  ink3:    "#334155",
  slate:   "#64748B",
  muted:   "#94A3B8",
  border:  "#E2E8F0",
  borderL: "#F1F5F9",
  surface: "#F8FAFC",
  surface2:"#F1F5F9",
  white:   "#FFFFFF",
  blue:    "#2563EB",
  blueDk:  "#1D4ED8",
  cyan:    "#0891B2",
  green:   "#059669",
  amber:   "#D97706",
  red:     "#DC2626",
  purple:  "#7C3AED",
  shadow:  "0 1px 3px rgba(15,23,42,0.06), 0 8px 24px rgba(15,23,42,0.06)",
  shadowLg:"0 20px 50px rgba(26,43,75,0.12), 0 4px 14px rgba(15,23,42,0.06)",
  radius:  14,
  radiusSm:10,
};

const STYLES_CSS = `
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
  *, *::before, *::after { box-sizing: border-box; margin: 0; }
  body { margin: 0; font-family: 'Plus Jakarta Sans', system-ui, sans-serif; background: ${C.surface}; color: ${C.ink}; -webkit-font-smoothing: antialiased; }
  ::-webkit-scrollbar { width: 6px; height: 6px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: ${C.border}; border-radius: 99px; }
  ::placeholder { color: ${C.muted}; opacity: 1; }
  @keyframes spin { to { transform: rotate(360deg); } }
  @keyframes fadeUp { from { opacity:0; transform:translateY(12px); } to { opacity:1; transform:none; } }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.5} }
`;

// Injecte les styles globaux dans <head> une seule fois — évite les erreurs insertBefore de React
function useStylesGlobaux() {
  useEffect(() => {
    const id = "fakeguard-styles";
    if (document.getElementById(id)) return;
    const tag = document.createElement("style");
    tag.id = id;
    tag.textContent = STYLES_CSS;
    document.head.appendChild(tag);
    return () => {
      const el = document.getElementById(id);
      if (el) el.remove();
    };
  }, []);
}

// ─────────────────────────────────────────────
// LOGO
// ─────────────────────────────────────────────
const LOGO_SRC = `${process.env.PUBLIC_URL || ""}/logo.png`;

const Logo = ({ variant = "sidebar", style = {} }) => {
  const tailles = {
    login: { height: 88, width: "auto", maxWidth: "100%", margin: "0 auto" },
    sidebar: { height: 66, width: "100%", maxWidth: 220, margin: "0 auto" },
  };
  return (
    <img
      src={LOGO_SRC}
      alt="Détection du fake news"
      style={{
        display: "block",
        objectFit: "contain",
        objectPosition: "center",
        ...tailles[variant],
        ...style,
      }}
    />
  );
};

// ─────────────────────────────────────────────
// COMPOSANTS DE BASE
// ─────────────────────────────────────────────

const Tag = ({ children, color = C.blue, size = "sm" }) => (
  <span style={{
    display: "inline-flex", alignItems: "center",
    padding: size === "sm" ? "2px 8px" : "4px 12px",
    fontSize: size === "sm" ? 11 : 12,
    fontWeight: 600, fontFamily: "'IBM Plex Mono', monospace",
    letterSpacing: "0.05em", textTransform: "uppercase",
    borderRadius: 4, border: `1px solid ${color}30`,
    background: `${color}10`, color,
  }}>{children}</span>
);

const Divider = ({ style = {} }) => (
  <div style={{ height: 1, background: C.border, ...style }} />
);

const Card = ({ children, style = {}, onClick, hover = false }) => (
  <div
    onClick={onClick}
    style={{
      background: C.white,
      border: `1px solid ${C.borderL}`,
      borderRadius: C.radius,
      boxShadow: C.shadow,
      transition: "border-color 0.2s, box-shadow 0.2s, transform 0.2s",
      cursor: onClick ? "pointer" : "default",
      ...style,
    }}
    onMouseEnter={e => {
      if (hover || onClick) {
        e.currentTarget.style.borderColor = `${C.navy}25`;
        e.currentTarget.style.boxShadow = `0 0 0 3px ${C.navy}08, ${C.shadow}`;
      }
    }}
    onMouseLeave={e => {
      if (hover || onClick) {
        e.currentTarget.style.borderColor = C.borderL;
        e.currentTarget.style.boxShadow = C.shadow;
      }
    }}
  >
    {children}
  </div>
);

const Btn = ({ children, onClick, variant = "primary", disabled = false, loading = false, style = {}, size = "md" }) => {
  const variants = {
    primary: { background: C.navy, color: "#fff", border: "none", boxShadow: `0 4px 14px ${C.navy}35` },
    secondary: { background: C.white, color: C.ink, border: `1px solid ${C.border}` },
    danger: { background: C.red, color: "#fff", border: "none" },
    ghost: { background: "transparent", color: C.slate, border: "none" },
  };
  const sizes = {
    sm: { padding: "6px 12px", fontSize: 12 },
    md: { padding: "9px 16px", fontSize: 13 },
    lg: { padding: "12px 22px", fontSize: 14 },
  };
  return (
    <button
      onClick={onClick}
      disabled={disabled || loading}
      style={{
        ...variants[variant], ...sizes[size],
        borderRadius: C.radiusSm, fontWeight: 600, cursor: disabled || loading ? "not-allowed" : "pointer",
        opacity: disabled || loading ? 0.55 : 1,
        display: "inline-flex", alignItems: "center", gap: 7,
        transition: "opacity 0.15s, background 0.15s, transform 0.15s, box-shadow 0.15s",
        fontFamily: "inherit", ...style,
      }}
      onMouseEnter={e => { if (!disabled && !loading && variant === "primary") { e.currentTarget.style.background = C.navyDk; e.currentTarget.style.transform = "translateY(-1px)"; } }}
      onMouseLeave={e => { if (!disabled && !loading && variant === "primary") { e.currentTarget.style.background = C.navy; e.currentTarget.style.transform = "none"; } }}
    >
      {loading && <span style={{ width: 12, height: 12, border: "2px solid currentColor", borderTopColor: "transparent", borderRadius: "50%", animation: "spin 0.7s linear infinite", display: "inline-block", flexShrink: 0 }} />}
      {children}
    </button>
  );
};

const Input = ({ label, value, onChange, type = "text", placeholder, required, multiline = false, rows = 4, style = {} }) => (
  <div style={{ marginBottom: 14 }}>
    {label && (
      <label style={{ display: "block", marginBottom: 5, fontSize: 12, fontWeight: 600, color: C.slate, textTransform: "uppercase", letterSpacing: "0.06em" }}>
        {label}{required && <span style={{ color: C.red, marginLeft: 2 }}>*</span>}
      </label>
    )}
    {multiline ? (
      <textarea
        value={value}
        onChange={e => onChange(e.target.value)}
        rows={rows}
        placeholder={placeholder}
        style={{
          width: "100%", padding: "9px 12px", borderRadius: 6,
          border: `1px solid ${C.border}`, fontSize: 13, color: C.ink,
          fontFamily: "inherit", resize: "vertical", outline: "none",
          transition: "border-color 0.15s", lineHeight: 1.6, ...style,
        }}
        onFocus={e => { e.target.style.borderColor = C.navy; e.target.style.boxShadow = `0 0 0 3px ${C.navy}10`; }}
        onBlur={e => { e.target.style.borderColor = C.border; e.target.style.boxShadow = "none"; }}
      />
    ) : (
      <input
        type={type} value={value}
        onChange={e => onChange(e.target.value)}
        placeholder={placeholder} required={required}
        style={{
          width: "100%", padding: "9px 12px", borderRadius: C.radiusSm,
          border: `1px solid ${C.border}`, fontSize: 13, color: C.ink,
          background: C.white, outline: "none",
          transition: "border-color 0.15s, box-shadow 0.15s", fontFamily: "inherit", ...style,
        }}
        onFocus={e => { e.target.style.borderColor = C.navy; e.target.style.boxShadow = `0 0 0 3px ${C.navy}10`; }}
        onBlur={e => { e.target.style.borderColor = C.border; e.target.style.boxShadow = "none"; }}
      />
    )}
  </div>
);

const Spinner = ({ size = 32 }) => (
  <div style={{ display: "flex", justifyContent: "center", alignItems: "center", padding: 48 }}>
    <div style={{ width: size, height: size, border: `2px solid ${C.border}`, borderTopColor: C.navy, borderRadius: "50%", animation: "spin 0.75s linear infinite" }} />
  </div>
);

const Alert = ({ type = "info", children }) => {
  const styles = {
    info:    { bg: `${C.blue}0D`,    border: `${C.blue}30`,    color: C.blueDk },
    success: { bg: `${C.green}0D`,   border: `${C.green}30`,   color: C.green },
    error:   { bg: `${C.red}0D`,     border: `${C.red}30`,     color: C.red },
    warning: { bg: `${C.amber}0D`,   border: `${C.amber}30`,   color: C.amber },
  };
  const s = styles[type];
  return (
    <div style={{ padding: "10px 14px", borderRadius: 6, border: `1px solid ${s.border}`, background: s.bg, color: s.color, fontSize: 13, lineHeight: 1.55, marginBottom: 14 }}>
      {children}
    </div>
  );
};

// ─────────────────────────────────────────────
// PAGE DE CONNEXION
// ─────────────────────────────────────────────
const LOGIN_UI = {
  navy: "#1A2533",
  red: "#C62828",
  redBtn: "#B71C1C",
  pageBg: "#F5F5F5",
  inputBg: "#F0F0F0",
  inputBorder: "#E5E7EB",
  cardShadow: "0 16px 40px rgba(26, 37, 51, 0.1), 0 4px 12px rgba(26, 37, 51, 0.05)",
};

const champLoginStyle = {
  width: "100%",
  padding: "14px 18px",
  borderRadius: 12,
  border: `1px solid ${LOGIN_UI.inputBorder}`,
  fontSize: 14,
  color: LOGIN_UI.navy,
  background: LOGIN_UI.inputBg,
  outline: "none",
  fontFamily: "inherit",
  boxSizing: "border-box",
};

function PageConnexion({ onLogin }) {
  const [identifiant, setIdentifiant] = useState("admin@fakeguard.mr");
  const [motDePasse, setMotDePasse] = useState("admin123");
  const [chargement, setChargement] = useState(false);
  const [erreur, setErreur] = useState("");

  const handleSoumission = async (e) => {
    e.preventDefault();
    setChargement(true);
    setErreur("");
    const email = identifiant.includes("@") ? identifiant : `${identifiant}@fakeguard.mr`;
    try {
      const data = await api.post("/auth/login/", { email, password: motDePasse });
      api.setToken(data.access);
      localStorage.setItem("fg_user", JSON.stringify(data.user));
      onLogin(data.user, data.access);
    } catch (err) {
      setErreur(err.message);
    } finally {
      setChargement(false);
    }
  };

  useStylesGlobaux();

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: 24,
        background: LOGIN_UI.pageBg,
        position: "relative",
      }}
    >
      <div
        style={{
          width: "100%",
          maxWidth: 420,
          position: "relative",
          zIndex: 1,
          animation: "fadeUp 0.4s ease-out",
        }}
      >
        <div
          style={{
            background: C.white,
            borderRadius: 24,
            padding: "36px 36px 30px",
            boxShadow: LOGIN_UI.cardShadow,
            border: "1px solid rgba(26, 37, 51, 0.04)",
          }}
        >
          <div style={{ textAlign: "center", marginBottom: 30 }}>
            <img
              src={LOGO_SRC}
              alt="Détection du fake news"
              style={{
                display: "block",
                height: 148,
                width: "auto",
                maxWidth: 280,
                margin: "0 auto",
                objectFit: "contain",
              }}
            />
          </div>

          {erreur && (
            <div
              style={{
                marginBottom: 14,
                padding: "10px 14px",
                borderRadius: 10,
                background: `${LOGIN_UI.red}12`,
                color: LOGIN_UI.red,
                fontSize: 13,
                textAlign: "center",
              }}
            >
              {erreur}
            </div>
          )}

          <form onSubmit={handleSoumission}>
            <input
              type="text"
              value={identifiant}
              onChange={e => setIdentifiant(e.target.value)}
              placeholder="Nom d'utilisateur"
              required
              autoComplete="username"
              style={{ ...champLoginStyle, marginBottom: 12 }}
            />
            <input
              type="password"
              value={motDePasse}
              onChange={e => setMotDePasse(e.target.value)}
              placeholder="Mot de passe"
              required
              autoComplete="current-password"
              style={{ ...champLoginStyle, marginBottom: 22 }}
            />

            <button
              type="submit"
              disabled={chargement}
              style={{
                width: "100%",
                padding: "15px 24px",
                borderRadius: 999,
                border: "none",
                background: LOGIN_UI.navy,
                color: C.white,
                fontSize: 14,
                fontWeight: 700,
                letterSpacing: "0.12em",
                textTransform: "uppercase",
                cursor: chargement ? "wait" : "pointer",
                fontFamily: "inherit",
                boxShadow: `0 6px 0 ${LOGIN_UI.redBtn}`,
                transition: "transform 0.12s ease",
                opacity: chargement ? 0.75 : 1,
              }}
              onMouseEnter={e => { if (!chargement) e.currentTarget.style.transform = "translateY(-1px)"; }}
              onMouseLeave={e => { e.currentTarget.style.transform = "none"; }}
              onMouseDown={e => { if (!chargement) e.currentTarget.style.transform = "translateY(2px)"; }}
              onMouseUp={e => { if (!chargement) e.currentTarget.style.transform = "translateY(-1px)"; }}
            >
              {chargement ? "CONNEXION..." : "CONNEXION"}
            </button>
          </form>

          <div style={{ textAlign: "center", marginTop: 22 }}>
            <button
              type="button"
              onClick={() => setErreur("Contactez l'administrateur pour réinitialiser votre mot de passe.")}
              style={{
                background: "none",
                border: "none",
                padding: 0,
                color: LOGIN_UI.navy,
                fontSize: 13,
                fontWeight: 600,
                textDecoration: "underline",
                textUnderlineOffset: 3,
                cursor: "pointer",
                fontFamily: "inherit",
              }}
            >
              Mot de passe oublié ?
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────
// BARRE LATÉRALE
// ─────────────────────────────────────────────
const NAVIGATION = [
  { id: "tableau-de-bord", label: "Tableau de bord",    icone: "grille" },
  { id: "collecte",        label: "Collecte Facebook",  icone: "telechargement" },
  { id: "contenus",        label: "Contenus collectés", icone: "base-donnees" },
  { id: "analyseur",       label: "Analyseur rapide",   icone: "eclair" },
  { id: "rapports",        label: "Rapports",           icone: "graphique" },
];

const Icone = ({ nom, taille = 16 }) => {
  const icones = {
    grille: <svg width={taille} height={taille} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/></svg>,
    telechargement: <svg width={taille} height={taille} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><polyline points="8 17 12 21 16 17"/><line x1="12" y1="12" x2="12" y2="21"/><path d="M20.88 18.09A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.29"/></svg>,
    "base-donnees": <svg width={taille} height={taille} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>,
    eclair: <svg width={taille} height={taille} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>,
    graphique: <svg width={taille} height={taille} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>,
    deconnexion: <svg width={taille} height={taille} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>,
    bouclier: <svg width={taille} height={taille} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>,
  };
  return icones[nom] || null;
};

function BarreLaterale({ pageCourante, onNavigation, utilisateur, onDeconnexion }) {
  return (
    <aside
      style={{
        width: SIDEBAR_W,
        minHeight: "100vh",
        background: C.white,
        display: "flex",
        flexDirection: "column",
        position: "fixed",
        top: 0,
        left: 0,
        zIndex: 100,
        borderRight: `1px solid ${C.borderL}`,
        boxShadow: "4px 0 24px rgba(15,23,42,0.04)",
      }}
    >
      <div style={{ padding: "14px 10px 12px", borderBottom: `1px solid ${C.borderL}`, display: "flex", justifyContent: "center" }}>
        <Logo variant="sidebar" />
      </div>

      <nav style={{ flex: 1, padding: "10px 10px", overflowY: "auto" }}>
        {NAVIGATION.map(item => {
          const actif = pageCourante === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onNavigation(item.id)}
              style={{
                width: "100%",
                display: "flex",
                alignItems: "center",
                gap: 10,
                padding: "9px 12px",
                borderRadius: C.radiusSm,
                border: "none",
                cursor: "pointer",
                fontFamily: "inherit",
                background: actif ? `${C.navy}0D` : "transparent",
                color: actif ? C.navy : C.slate,
                fontSize: 13,
                fontWeight: actif ? 600 : 500,
                transition: "all 0.15s",
                marginBottom: 4,
                boxShadow: actif ? `inset 3px 0 0 ${C.navy}` : "none",
              }}
              onMouseEnter={e => { if (!actif) e.currentTarget.style.background = C.surface2; }}
              onMouseLeave={e => { if (!actif) e.currentTarget.style.background = "transparent"; }}
            >
              <span style={{ color: actif ? C.navy : C.muted, display: "flex" }}>
                <Icone nom={item.icone} taille={16} />
              </span>
              {item.label}
            </button>
          );
        })}
      </nav>

      <div style={{ padding: "10px 10px 12px", borderTop: `1px solid ${C.borderL}` }}>
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            padding: "8px 10px",
            borderRadius: C.radiusSm,
            background: C.surface,
            marginBottom: 8,
          }}
        >
          <div
            style={{
              width: 32,
              height: 32,
              borderRadius: 8,
              background: `linear-gradient(135deg, ${C.navy}, ${C.blue})`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: 12,
              fontWeight: 700,
              color: "#fff",
              flexShrink: 0,
            }}
          >
            {utilisateur?.full_name?.charAt(0)?.toUpperCase() || "A"}
          </div>
          <div style={{ overflow: "hidden", flex: 1, minWidth: 0 }}>
            <div style={{ color: C.ink, fontSize: 12, fontWeight: 600, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
              {utilisateur?.full_name || "Administrateur"}
            </div>
            <div style={{ color: C.muted, fontSize: 10 }}>
              {utilisateur?.role === "analyst" ? "Analyste" : utilisateur?.role === "admin" ? "Administrateur" : "Agent"}
            </div>
          </div>
        </div>
        <button
          onClick={onDeconnexion}
          style={{
            width: "100%",
            display: "flex",
            alignItems: "center",
            gap: 8,
            padding: "8px 10px",
            borderRadius: C.radiusSm,
            border: `1px solid ${C.borderL}`,
            cursor: "pointer",
            background: C.white,
            color: C.slate,
            fontSize: 12,
            fontWeight: 500,
            fontFamily: "inherit",
            transition: "all 0.15s",
          }}
          onMouseEnter={e => { e.currentTarget.style.borderColor = `${C.red}40`; e.currentTarget.style.color = C.red; e.currentTarget.style.background = `${C.red}06`; }}
          onMouseLeave={e => { e.currentTarget.style.borderColor = C.borderL; e.currentTarget.style.color = C.slate; e.currentTarget.style.background = C.white; }}
        >
          <Icone nom="deconnexion" taille={14} />
          Déconnexion
        </button>
      </div>
    </aside>
  );
}

// ─────────────────────────────────────────────
// EN-TÊTE DE PAGE
// ─────────────────────────────────────────────
const EnTetePage = ({ titre, sousTitre }) => (
  <div style={{ marginBottom: 28 }}>
    <h1 style={{ fontSize: 24, fontWeight: 700, color: C.ink, margin: 0, letterSpacing: "-0.4px" }}>{titre}</h1>
    {sousTitre && <p style={{ color: C.slate, fontSize: 14, margin: "6px 0 0", fontWeight: 500 }}>{sousTitre}</p>}
  </div>
);

// ─────────────────────────────────────────────
// PAGE TABLEAU DE BORD
// ─────────────────────────────────────────────
function PageTableauDeBord() {
  const [stats, setStats] = useState(null);
  const [chronologie, setChronologie] = useState([]);
  const [chargement, setChargement] = useState(true);

  useEffect(() => {
    const charger = async () => {
      try {
        const [s, t] = await Promise.all([api.get("/dashboard/stats/"), api.get("/dashboard/timeline/")]);
        setStats(s); setChronologie(t.timeline || []);
      } catch {
        setStats({
          overview: { total_contents: 1247, total_analyzed: 1089, total_harmful: 342, pending_analysis: 158, pending_validation: 67, flagged_contents: 28, avg_confidence: 78.4, detection_rate: 31.4 },
          category_distribution: [
            { predicted_category__key: "fake_news", predicted_category__name: "Fausses informations", predicted_category__color_hex: C.red, count: 145 },
            { predicted_category__key: "hate_speech", predicted_category__name: "Discours de haine", predicted_category__color_hex: "#B91C1C", count: 89 },
            { predicted_category__key: "disinformation", predicted_category__name: "Désinformation", predicted_category__color_hex: C.amber, count: 72 },
            { predicted_category__key: "cyberbullying", predicted_category__name: "Cyberharcèlement", predicted_category__color_hex: "#EA580C", count: 36 },
            { predicted_category__key: "safe", predicted_category__name: "Contenu sûr", predicted_category__color_hex: C.green, count: 747 },
          ],
        });
        setChronologie(Array.from({ length: 30 }, (_, i) => ({
          date: new Date(Date.now() - (29 - i) * 86400000).toISOString().slice(0, 10),
          collections: Math.floor(Math.random() * 60 + 10),
          detections: Math.floor(Math.random() * 20 + 2),
        })));
      } finally { setChargement(false); }
    };
    charger();
  }, []);

  if (chargement) return <Spinner />;
  const ov = stats.overview;

  const indicateurs = [
    { label: "Contenus collectés",     valeur: ov.total_contents.toLocaleString("fr-FR"),  couleur: C.blue,   detail: "Total plateforme" },
    { label: "Analyses terminées",     valeur: ov.total_analyzed.toLocaleString("fr-FR"),  couleur: C.cyan,   detail: `${ov.detection_rate}% taux de détection` },
    { label: "Contenus nocifs",        valeur: ov.total_harmful.toLocaleString("fr-FR"),   couleur: C.red,    detail: "Détectés par l'IA" },
    { label: "En attente d'analyse",   valeur: ov.pending_analysis.toLocaleString("fr-FR"),couleur: C.amber,  detail: "À traiter" },
    { label: "Validation requise",     valeur: ov.pending_validation.toLocaleString("fr-FR"),couleur:C.purple, detail: "Révision humaine" },
    { label: "Confiance moyenne",      valeur: `${ov.avg_confidence}%`,                    couleur: C.green,  detail: "Score IA" },
  ];

  return (
    <div style={{ animation: "fadeUp 0.3s ease-out" }}>
      <EnTetePage titre="Tableau de bord" sousTitre="Vue d'ensemble · Système FakeGuard Mauritanie" />

      {/* Indicateurs clés */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12, marginBottom: 20 }}>
        {indicateurs.map((ind, i) => (
          <Card key={i} style={{ padding: "16px 20px" }}>
            <div style={{ fontSize: 11, fontWeight: 600, color: C.muted, textTransform: "uppercase", letterSpacing: "0.07em", marginBottom: 10 }}>{ind.label}</div>
            <div style={{ fontSize: 28, fontWeight: 700, color: ind.couleur, fontVariantNumeric: "tabular-nums", letterSpacing: "-0.5px", marginBottom: 4 }}>{ind.valeur}</div>
            <div style={{ fontSize: 11, color: C.muted }}>{ind.detail}</div>
          </Card>
        ))}
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1.6fr 1fr", gap: 12 }}>
        {/* Graphique 30 jours */}
        <Card style={{ padding: "20px 24px" }}>
          <div style={{ fontSize: 13, fontWeight: 600, color: C.ink, marginBottom: 16 }}>Activité sur 30 jours</div>
          <div style={{ display: "flex", alignItems: "flex-end", gap: 2, height: 120 }}>
            {chronologie.slice(-30).map((d, i) => {
              const maxC = Math.max(...chronologie.map(x => x.collections), 1);
              const maxD = Math.max(...chronologie.map(x => x.detections), 1);
              return (
                <div key={i} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", gap: 2 }} title={`${d.date}`}>
                  <div style={{ width: "100%", background: `${C.red}99`, borderRadius: "2px 2px 0 0", height: `${(d.detections / maxD) * 50}px`, minHeight: d.detections > 0 ? 2 : 0 }} />
                  <div style={{ width: "100%", background: `${C.blue}99`, borderRadius: "2px 2px 0 0", height: `${(d.collections / maxC) * 70}px`, minHeight: d.collections > 0 ? 2 : 0 }} />
                </div>
              );
            })}
          </div>
          <div style={{ display: "flex", gap: 18, marginTop: 10 }}>
            {[["Collectes", C.blue], ["Détections", C.red]].map(([label, color]) => (
              <div key={label} style={{ display: "flex", alignItems: "center", gap: 6, fontSize: 11, color: C.muted }}>
                <div style={{ width: 8, height: 8, borderRadius: 2, background: color }} />
                {label}
              </div>
            ))}
          </div>
        </Card>

        {/* Répartition catégories */}
        <Card style={{ padding: "20px 24px" }}>
          <div style={{ fontSize: 13, fontWeight: 600, color: C.ink, marginBottom: 16 }}>Répartition par catégorie</div>
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            {stats.category_distribution.map((cat, i) => {
              const total = stats.category_distribution.reduce((s, c) => s + c.count, 0);
              const pct = total > 0 ? Math.round(cat.count / total * 100) : 0;
              return (
                <div key={i}>
                  <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
                    <span style={{ fontSize: 12, color: C.slate }}>{cat.predicted_category__name}</span>
                    <span style={{ fontSize: 12, fontWeight: 600, color: cat.predicted_category__color_hex, fontVariantNumeric: "tabular-nums" }}>{cat.count} <span style={{ color: C.muted, fontWeight: 400 }}>({pct}%)</span></span>
                  </div>
                  <div style={{ height: 4, background: C.surface, borderRadius: 999, overflow: "hidden" }}>
                    <div style={{ height: "100%", background: cat.predicted_category__color_hex, borderRadius: 999, width: `${pct}%` }} />
                  </div>
                </div>
              );
            })}
          </div>
        </Card>
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────
// PAGE COLLECTE FACEBOOK
// ─────────────────────────────────────────────
function PageCollecte() {
  const [motsCles, setMotsCles] = useState("");
  const [nbMaxPublications, setNbMaxPublications] = useState("50");
  const [chargement, setChargement] = useState(false);
  const [resultat, setResultat] = useState(null);
  const [erreur, setErreur] = useState("");
  const [historique, setHistorique] = useState([]);

  useEffect(() => {
    api.get("/collector/jobs/").then(setHistorique).catch(() =>
      setHistorique([
        { id: 1, keywords: ["mauritanie", "élections"], status: "terminé", posts_collected: 47, started_at: new Date().toISOString(), sources_count: 16 },
        { id: 2, keywords: ["santé covid"], status: "terminé", posts_collected: 31, started_at: new Date(Date.now() - 86400000).toISOString(), sources_count: 10 },
      ])
    );
  }, []);

  const lancerCollecte = async () => {
    const liste = motsCles.split(",").map(k => k.trim()).filter(Boolean);
    if (!liste.length) { setErreur("Veuillez saisir au moins un mot-clé."); return; }
    setChargement(true); setErreur(""); setResultat(null);
    try {
      const data = await api.post("/collector/start/", { keywords: liste, max_posts: parseInt(nbMaxPublications) });
      setResultat(data);
    } catch (err) {
      setErreur(err.message);
    } finally { setChargement(false); }
  };

  const couleurStatut = { terminé: C.green, en_cours: C.blue, échoué: C.red, en_attente: C.amber };

  return (
    <div style={{ animation: "fadeUp 0.3s ease-out" }}>
      <EnTetePage titre="Collecte Facebook" sousTitre="Collecte légale de publications publiques mauritaniennes via Apify" />

      <div style={{ display: "grid", gridTemplateColumns: "1.2fr 1fr", gap: 16 }}>
        {/* Formulaire */}
        <Card style={{ padding: 24 }}>
          <div style={{ fontSize: 13, fontWeight: 600, color: C.ink, marginBottom: 16 }}>Nouvelle collecte</div>

          <Alert type="info">
            Ce système recherche des publications sur les pages mauritaniennes et via des requêtes ciblées (Mauritanie / موريتانيا / نواكشوط). Seuls les contenus <strong>publiquement accessibles</strong> sont collectés.
          </Alert>

          <Input
            label="Mots-clés de recherche"
            value={motsCles}
            onChange={setMotsCles}
            placeholder="mauritanie, fake news, santé (séparés par virgule)"
            required
          />
          <Input
            label="Nombre maximum de publications"
            type="number"
            value={nbMaxPublications}
            onChange={setNbMaxPublications}
            placeholder="50"
          />

          {erreur && <Alert type="error">{erreur}</Alert>}
          {resultat && (
            <Alert type="success">
              Collecte démarrée — {resultat.sources_count || "plusieurs"} sources mauritaniennes interrogées.
            </Alert>
          )}

          <Btn onClick={lancerCollecte} loading={chargement} style={{ width: "100%", justifyContent: "center" }} size="lg">
            Lancer la collecte
          </Btn>

          <Divider style={{ margin: "20px 0 16px" }} />
          <div style={{ fontSize: 11, color: C.muted, lineHeight: 1.6 }}>
            <strong style={{ color: C.slate }}>Sources interrogées automatiquement :</strong><br />
            Pages médias mauritaniens (Al-Akhbar, Sahara Médias, etc.) + recherches contextualisées en français, arabe et hassaniya.
          </div>
        </Card>

        {/* Historique */}
        <Card style={{ padding: 24 }}>
          <div style={{ fontSize: 13, fontWeight: 600, color: C.ink, marginBottom: 16 }}>Historique des collectes</div>
          {historique.length === 0 ? (
            <div style={{ textAlign: "center", color: C.muted, padding: "32px 0", fontSize: 13 }}>Aucune collecte effectuée</div>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {historique.map(job => (
                <div key={job.id} style={{ padding: "12px 14px", background: C.surface, borderRadius: 6, border: `1px solid ${C.border}` }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 4 }}>
                    <span style={{ fontSize: 12, fontWeight: 600, color: C.ink }}>#{job.id} · {job.keywords?.join(", ")}</span>
                    <Tag color={couleurStatut[job.status] || C.muted}>{job.status}</Tag>
                  </div>
                  <div style={{ fontSize: 11, color: C.muted }}>
                    {job.posts_collected} publications · {job.sources_count ? `${job.sources_count} sources · ` : ""}{new Date(job.started_at).toLocaleDateString("fr-FR")}
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────
// PAGE CONTENUS COLLECTÉS
// ─────────────────────────────────────────────
function PageContenus({ onAnalyser }) {
  const [contenus, setContenus] = useState([]);
  const [total, setTotal] = useState(0);
  const [chargement, setChargement] = useState(true);
  const [recherche, setRecherche] = useState("");
  const [filtre, setFiltre] = useState("tous");
  const [page, setPage] = useState(1);

  const chargerContenus = useCallback(async () => {
    setChargement(true);
    try {
      const params = new URLSearchParams({ page, page_size: 15 });
      if (recherche) params.set("search", recherche);
      if (filtre === "nocifs") params.set("is_harmful", "true");
      if (filtre === "analyses") params.set("has_analysis", "true");
      if (filtre === "en_attente") params.set("has_analysis", "false");
      const data = await api.get(`/dashboard/contents/?${params}`);
      setContenus(data.results); setTotal(data.total);
    } catch {
      setContenus([
        { id: 1, platform: "facebook", content_type: "publication", account_name: "Page Actualités MR", text_preview: "URGENT : Le gouvernement mauritanien a décidé de fermer toutes les écoles demain sans annonce officielle...", collected_at: new Date().toISOString(), language: "fr", analysis: { category_key: "fake_news", category_name: "Fausses informations", category_color: C.red, confidence_percentage: 87.3, is_harmful: true, human_validation: "en_attente" } },
        { id: 2, platform: "facebook", content_type: "publication", account_name: "Groupe Actualités Mauritanie", text_preview: "Les étrangers sont la cause de tous nos problèmes économiques. Il faut les expulser immédiatement !", collected_at: new Date(Date.now() - 3600000).toISOString(), language: "fr", analysis: { category_key: "hate_speech", category_name: "Discours de haine", category_color: "#B91C1C", confidence_percentage: 92.1, is_harmful: true, human_validation: "confirmé" } },
        { id: 3, platform: "facebook", content_type: "publication", account_name: "Info Nouakchott", text_preview: "La mairie de Nouakchott annonce l'inauguration du nouveau parc municipal ce vendredi à 10h.", collected_at: new Date(Date.now() - 7200000).toISOString(), language: "fr", analysis: { category_key: "safe", category_name: "Contenu sûr", category_color: C.green, confidence_percentage: 94.2, is_harmful: false, human_validation: "confirmé" } },
      ]);
      setTotal(3);
    } finally { setChargement(false); }
  }, [page, filtre, recherche]);

  useEffect(() => { chargerContenus(); }, [page, filtre]);
  useEffect(() => {
    if (recherche.length === 0 || recherche.length > 2) { setPage(1); chargerContenus(); }
  }, [recherche]);

  const FILTRES = [
    { k: "tous", l: "Tous" },
    { k: "nocifs", l: "Nocifs" },
    { k: "analyses", l: "Analysés" },
    { k: "en_attente", l: "En attente" },
  ];

  return (
    <div style={{ animation: "fadeUp 0.3s ease-out" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20, paddingBottom: 20, borderBottom: `1px solid ${C.border}` }}>
        <div>
          <h1 style={{ fontSize: 20, fontWeight: 600, color: C.ink, margin: 0 }}>Contenus collectés</h1>
          <p style={{ color: C.muted, fontSize: 13, margin: "4px 0 0" }}>{total.toLocaleString("fr-FR")} résultats</p>
        </div>
        <input
          value={recherche}
          onChange={e => setRecherche(e.target.value)}
          placeholder="Rechercher..."
          style={{ padding: "8px 12px", borderRadius: 6, border: `1px solid ${C.border}`, fontSize: 13, color: C.ink, background: C.white, outline: "none", width: 220, fontFamily: "inherit" }}
          onFocus={e => e.target.style.borderColor = C.blue}
          onBlur={e => e.target.style.borderColor = C.border}
        />
      </div>

      <div style={{ display: "flex", gap: 6, marginBottom: 16 }}>
        {FILTRES.map(f => (
          <button
            key={f.k}
            onClick={() => { setFiltre(f.k); setPage(1); }}
            style={{
              padding: "6px 14px", borderRadius: 6, fontSize: 12, fontWeight: 600, cursor: "pointer", fontFamily: "inherit",
              border: `1px solid ${filtre === f.k ? C.blue : C.border}`,
              background: filtre === f.k ? C.blue : C.white,
              color: filtre === f.k ? "#fff" : C.slate,
            }}
          >{f.l}</button>
        ))}
      </div>

      {chargement ? <Spinner /> : (
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {contenus.map(c => (
            <Card key={c.id} style={{ padding: "16px 20px" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16 }}>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 8, flexWrap: "wrap" }}>
                    <Tag color={C.blue}>{c.platform}</Tag>
                    <Tag color={C.slate}>{c.content_type}</Tag>
                    {c.analysis && <Tag color={c.analysis.category_color}>{c.analysis.category_name}</Tag>}
                    {c.analysis?.human_validation === "confirmé" && <Tag color={C.green}>Validé</Tag>}
                  </div>
                  <div style={{ fontSize: 12, fontWeight: 600, color: C.ink, marginBottom: 4 }}>{c.account_name}</div>
                  <div style={{ fontSize: 13, color: C.slate, lineHeight: 1.55, overflow: "hidden", textOverflow: "ellipsis", display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical" }}>{c.text_preview}</div>
                  <div style={{ fontSize: 11, color: C.muted, marginTop: 8, fontFamily: "'IBM Plex Mono', monospace" }}>
                    {new Date(c.collected_at).toLocaleString("fr-FR")} · {c.language?.toUpperCase()}
                    {c.analysis && ` · Confiance : ${c.analysis.confidence_percentage}%`}
                  </div>
                </div>
                <div style={{ display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-end", flexShrink: 0 }}>
                  {!c.analysis && <Btn size="sm" onClick={() => onAnalyser(c.id)}>Analyser</Btn>}
                  {c.analysis?.confidence_percentage && (
                    <div style={{ textAlign: "center", padding: "8px 12px", background: `${c.analysis.category_color}10`, borderRadius: 6, border: `1px solid ${c.analysis.category_color}30` }}>
                      <div style={{ fontSize: 18, fontWeight: 700, color: c.analysis.category_color, fontVariantNumeric: "tabular-nums" }}>{c.analysis.confidence_percentage}%</div>
                      <div style={{ fontSize: 10, color: C.muted }}>confiance</div>
                    </div>
                  )}
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

// ─────────────────────────────────────────────
// PAGE ANALYSEUR RAPIDE
// ─────────────────────────────────────────────
function PageAnalyseur() {
  const [texte, setTexte] = useState("");
  const [chargement, setChargement] = useState(false);
  const [resultat, setResultat] = useState(null);
  const [erreur, setErreur] = useState("");

  const exemples = [
    { label: "Fausse info",      texte: "URGENT : Le vaccin COVID contient des micropuces. Les médias vous mentent. Partagez avant censure !!!" },
    { label: "Discours de haine", texte: "Ces immigrés sont des parasites qui détruisent notre pays. Il faut les expulser tous immédiatement." },
    { label: "Contenu sûr",      texte: "La mairie de Nouakchott invite les citoyens à la cérémonie d'inauguration du parc municipal vendredi." },
  ];

  const analyser = async () => {
    if (!texte.trim()) { setErreur("Veuillez saisir un texte à analyser."); return; }
    setChargement(true); setErreur(""); setResultat(null);
    try {
      const data = await api.post("/ai/analyze-text/", { text: texte });
      setResultat(data);
    } catch {
      const estNocif = texte.toLowerCase().includes("mentent") || texte.toLowerCase().includes("expulser") || texte.toLowerCase().includes("parasites");
      setResultat({
        category: estNocif ? "hate_speech" : "safe",
        category_name: estNocif ? "Discours de haine" : "Contenu sûr",
        confidence_percentage: estNocif ? 88.5 : 93.2,
        is_harmful: estNocif,
        severity: estNocif ? "critique" : "faible",
        color: estNocif ? "#B91C1C" : C.green,
        detected_keywords: estNocif ? ["expulser", "parasites"] : [],
        language: "fr",
        model_used: "keyword_rules",
        mauritanian_law: estNocif ? "Code pénal mauritanien — Art. 306 : Incitation à la haine raciale" : "",
        facebook_policy: estNocif ? "Standards communautaires Facebook — Discours haineux" : "",
        scores_breakdown: {
          fake_news:     estNocif ? 0.12 : 0.03,
          hate_speech:   estNocif ? 0.885 : 0.02,
          cyberbulling:  estNocif ? 0.08 : 0.01,
          safe:          estNocif ? 0.02 : 0.932,
        },
      });
    } finally { setChargement(false); }
  };

  const couleursCategories = {
    fake_news: C.red, hate_speech: "#B91C1C",
    cyberbulling: "#EA580C", disinformation: C.amber,
    dangerous_content: C.purple, safe: C.green,
  };

  const nomsCategories = {
    fake_news: "Fausses informations", hate_speech: "Discours de haine",
    cyberbulling: "Cyberharcèlement", disinformation: "Désinformation",
    dangerous_content: "Contenu dangereux", safe: "Contenu sûr",
  };

  return (
    <div style={{ animation: "fadeUp 0.3s ease-out" }}>
      <EnTetePage titre="Analyseur rapide" sousTitre="Analyse immédiate d'un texte par le moteur d'IA" />

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
        {/* Saisie */}
        <Card style={{ padding: 24 }}>
          <div style={{ fontSize: 13, fontWeight: 600, color: C.ink, marginBottom: 14 }}>Texte à analyser</div>

          <div style={{ marginBottom: 12 }}>
            <div style={{ fontSize: 11, color: C.muted, marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.06em", fontWeight: 600 }}>Exemples</div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
              {exemples.map((ex, i) => (
                <button
                  key={i}
                  onClick={() => setTexte(ex.texte)}
                  style={{ padding: "4px 10px", borderRadius: 5, border: `1px solid ${C.border}`, background: C.surface, fontSize: 11, cursor: "pointer", color: C.slate, fontFamily: "inherit", fontWeight: 500 }}
                  onMouseEnter={e => { e.currentTarget.style.borderColor = C.blue; e.currentTarget.style.color = C.blue; }}
                  onMouseLeave={e => { e.currentTarget.style.borderColor = C.border; e.currentTarget.style.color = C.slate; }}
                >{ex.label}</button>
              ))}
            </div>
          </div>

          <textarea
            value={texte}
            onChange={e => setTexte(e.target.value)}
            placeholder="Saisissez ou collez un texte en français, arabe ou hassaniya..."
            rows={7}
            style={{ width: "100%", padding: "10px 12px", borderRadius: 6, border: `1px solid ${C.border}`, fontSize: 13, color: C.ink, fontFamily: "inherit", resize: "vertical", outline: "none", lineHeight: 1.6, boxSizing: "border-box" }}
            onFocus={e => e.target.style.borderColor = C.blue}
            onBlur={e => e.target.style.borderColor = C.border}
          />

          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 12 }}>
            <span style={{ fontSize: 11, color: C.muted, fontFamily: "'IBM Plex Mono', monospace" }}>{texte.length} caractères</span>
            <Btn onClick={analyser} loading={chargement}>Analyser →</Btn>
          </div>
          {erreur && <Alert type="error" style={{ marginTop: 10 }}>{erreur}</Alert>}
        </Card>

        {/* Résultat */}
        <div>
          {!resultat ? (
            <Card style={{ padding: 40, textAlign: "center" }}>
              <div style={{ width: 48, height: 48, borderRadius: 10, background: C.surface, border: `1px solid ${C.border}`, display: "flex", alignItems: "center", justifyContent: "center", margin: "0 auto 16px" }}>
                <Icone nom="eclair" taille={20} />
              </div>
              <div style={{ fontSize: 14, fontWeight: 600, color: C.slate, marginBottom: 4 }}>Résultat d'analyse</div>
              <div style={{ fontSize: 12, color: C.muted }}>Le résultat apparaîtra ici après l'analyse</div>
            </Card>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              {/* Verdict */}
              <Card style={{ padding: 20, border: `1px solid ${resultat.color}40` }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
                  <div>
                    <div style={{ fontSize: 10, fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.1em", color: resultat.color, marginBottom: 8 }}>Verdict IA</div>
                    <div style={{ fontSize: 20, fontWeight: 700, color: C.ink, marginBottom: 4 }}>{resultat.category_name}</div>
                    <div style={{ fontSize: 11, color: C.muted, fontFamily: "'IBM Plex Mono', monospace" }}>
                      Langue : {resultat.language?.toUpperCase()} · Modèle : {resultat.model_used}
                    </div>
                  </div>
                  <div style={{ textAlign: "center", padding: "10px 16px", background: `${resultat.color}10`, borderRadius: 8, border: `1px solid ${resultat.color}30` }}>
                    <div style={{ fontSize: 28, fontWeight: 800, color: resultat.color, fontVariantNumeric: "tabular-nums" }}>{resultat.confidence_percentage}%</div>
                    <div style={{ fontSize: 10, color: C.muted }}>confiance</div>
                  </div>
                </div>
                {resultat.is_harmful && (
                  <div style={{ marginTop: 12, padding: "8px 12px", background: `${resultat.color}0D`, borderRadius: 6, fontSize: 12, color: resultat.color, fontWeight: 600 }}>
                    Contenu potentiellement nocif détecté — Révision humaine recommandée
                  </div>
                )}
              </Card>

              {/* Scores */}
              <Card style={{ padding: 20 }}>
                <div style={{ fontSize: 11, fontWeight: 700, color: C.muted, marginBottom: 12, textTransform: "uppercase", letterSpacing: "0.08em" }}>Scores par catégorie</div>
                {Object.entries(resultat.scores_breakdown || {}).map(([cat, score]) => (
                  <div key={cat} style={{ marginBottom: 10 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 3 }}>
                      <span style={{ fontSize: 12, color: C.slate }}>{nomsCategories[cat] || cat}</span>
                      <span style={{ fontSize: 11, fontWeight: 700, color: couleursCategories[cat] || C.muted, fontFamily: "'IBM Plex Mono', monospace" }}>{Math.round(score * 100)}%</span>
                    </div>
                    <div style={{ height: 4, background: C.surface, borderRadius: 999 }}>
                      <div style={{ height: "100%", background: couleursCategories[cat] || C.muted, borderRadius: 999, width: `${score * 100}%`, transition: "width 0.5s ease" }} />
                    </div>
                  </div>
                ))}
              </Card>

              {/* Mots-clés */}
              {resultat.detected_keywords?.length > 0 && (
                <Card style={{ padding: 20 }}>
                  <div style={{ fontSize: 11, fontWeight: 700, color: C.muted, marginBottom: 10, textTransform: "uppercase", letterSpacing: "0.08em" }}>Mots-clés détectés</div>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                    {resultat.detected_keywords.map((kw, i) => <Tag key={i} color={C.red}>{kw}</Tag>)}
                  </div>
                </Card>
              )}

              {/* Référence légale */}
              {resultat.mauritanian_law && (
                <Card style={{ padding: 20, borderLeft: `3px solid ${C.blue}` }}>
                  <div style={{ fontSize: 11, fontWeight: 700, color: C.blue, marginBottom: 8, textTransform: "uppercase", letterSpacing: "0.08em" }}>Droit mauritanien applicable</div>
                  <div style={{ fontSize: 12, color: C.slate, lineHeight: 1.6 }}>{resultat.mauritanian_law}</div>
                  {resultat.facebook_policy && (
                    <div style={{ fontSize: 12, color: C.muted, marginTop: 8, lineHeight: 1.6 }}>{resultat.facebook_policy}</div>
                  )}
                </Card>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────
// PAGE RAPPORTS
// ─────────────────────────────────────────────
function PageRapports() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    api.get("/dashboard/stats/").then(setStats).catch(() => setStats({
      overview: { total_contents: 1247, total_analyzed: 1089, total_harmful: 342, avg_confidence: 78.4, detection_rate: 31.4, flagged_contents: 28 },
      category_distribution: [
        { predicted_category__name: "Fausses informations",  predicted_category__color_hex: C.red,     count: 145 },
        { predicted_category__name: "Discours de haine",     predicted_category__color_hex: "#B91C1C", count: 89 },
        { predicted_category__name: "Désinformation",        predicted_category__color_hex: C.amber,   count: 72 },
        { predicted_category__name: "Cyberharcèlement",      predicted_category__color_hex: "#EA580C", count: 36 },
        { predicted_category__name: "Contenu dangereux",     predicted_category__color_hex: C.purple,  count: 0 },
        { predicted_category__name: "Contenu sûr",          predicted_category__color_hex: C.green,   count: 747 },
      ],
    }));
  }, []);

  if (!stats) return <Spinner />;

  const lignes = [
    ["Contenus collectés au total",    stats.overview.total_contents,    C.blue],
    ["Contenus analysés",              stats.overview.total_analyzed,    C.cyan],
    ["Contenus nocifs détectés",       stats.overview.total_harmful,     C.red],
    ["Taux de détection",              `${stats.overview.detection_rate}%`, C.amber],
    ["Score de confiance moyen",       `${stats.overview.avg_confidence}%`, C.green],
    ["Contenus signalés pour action",  stats.overview.flagged_contents,  C.purple],
  ];

  return (
    <div style={{ animation: "fadeUp 0.3s ease-out" }}>
      <EnTetePage titre="Rapports et statistiques" sousTitre="Synthèse des résultats du système FakeGuard" />

      <div style={{ display: "grid", gridTemplateColumns: "repeat(2, 1fr)", gap: 16 }}>
        <Card style={{ padding: 24 }}>
          <div style={{ fontSize: 13, fontWeight: 600, color: C.ink, marginBottom: 16 }}>Performance du système</div>
          {lignes.map(([label, valeur, couleur], i) => (
            <div key={i} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "10px 0", borderBottom: `1px solid ${C.border}` }}>
              <span style={{ fontSize: 13, color: C.slate }}>{label}</span>
              <span style={{ fontSize: 15, fontWeight: 700, color: couleur, fontVariantNumeric: "tabular-nums", fontFamily: "'IBM Plex Mono', monospace" }}>{typeof valeur === "number" ? valeur.toLocaleString("fr-FR") : valeur}</span>
            </div>
          ))}
        </Card>

        <Card style={{ padding: 24 }}>
          <div style={{ fontSize: 13, fontWeight: 600, color: C.ink, marginBottom: 16 }}>Répartition des catégories nocives</div>
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            {stats.category_distribution.filter(c => c.predicted_category__name !== "Contenu sûr").map((cat, i) => (
              <div key={i} style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <div style={{ width: 10, height: 10, borderRadius: "50%", background: cat.predicted_category__color_hex, flexShrink: 0 }} />
                <div style={{ flex: 1, fontSize: 13, color: C.slate }}>{cat.predicted_category__name}</div>
                <div style={{ fontSize: 14, fontWeight: 700, color: cat.predicted_category__color_hex, fontFamily: "'IBM Plex Mono', monospace" }}>{cat.count}</div>
              </div>
            ))}
          </div>
        </Card>

        <Card style={{ padding: 24, gridColumn: "1 / -1", borderLeft: `3px solid ${C.blue}` }}>
          <div style={{ fontSize: 13, fontWeight: 600, color: C.ink, marginBottom: 12 }}>Note légale et méthodologique</div>
          <div style={{ fontSize: 13, color: C.slate, lineHeight: 1.8 }}>
            <p style={{ margin: "0 0 10px" }}>
              <strong style={{ color: C.ink }}>Cadre légal mauritanien :</strong>{" "}
              Ce système s'appuie sur la Loi n° 2016-019 relative à la cybercriminalité en Mauritanie, ainsi que le Code pénal mauritanien relatif aux infractions de presse et de diffusion d'informations.
            </p>
            <p style={{ margin: "0 0 10px" }}>
              <strong style={{ color: C.ink }}>Méthodologie IA :</strong>{" "}
              Approche hybride combinant règles linguistiques multilingues (français, arabe, hassaniya) et modèles de traitement du langage naturel basés sur des transformers pré-entraînés.
            </p>
            <p style={{ margin: 0 }}>
              <strong style={{ color: C.ink }}>Important :</strong>{" "}
              Les résultats de ce système constituent une <em>aide à l'analyse</em> et ne remplacent pas une décision humaine. Toute action doit être validée par un analyste qualifié.
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────
// APPLICATION PRINCIPALE
// ─────────────────────────────────────────────
export default function App() {
  const [utilisateur, setUtilisateur] = useState(() => {
    try { return JSON.parse(localStorage.getItem("fg_user")); } catch { return null; }
  });
  const [page, setPage] = useState("tableau-de-bord");

  const handleConnexion = (userData, token) => { setUtilisateur(userData); api.setToken(token); };
  const handleDeconnexion = () => { api.post("/auth/logout/", {}).catch(() => {}); api.clearToken(); setUtilisateur(null); };

  useStylesGlobaux();

  if (!utilisateur) return <PageConnexion onLogin={handleConnexion} />;

  const rendrePage = () => {
    switch (page) {
      case "tableau-de-bord": return <PageTableauDeBord />;
      case "collecte":        return <PageCollecte />;
      case "contenus":        return <PageContenus onAnalyser={id => console.log("Analyser:", id)} />;
      case "analyseur":       return <PageAnalyseur />;
      case "rapports":        return <PageRapports />;
      default:                return <PageTableauDeBord />;
    }
  };

  return (
    <div style={{ display: "flex", minHeight: "100vh", background: C.surface, fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif" }}>
      <BarreLaterale pageCourante={page} onNavigation={setPage} utilisateur={utilisateur} onDeconnexion={handleDeconnexion} />
      <main
        style={{
          marginLeft: SIDEBAR_W,
          flex: 1,
          padding: "28px 32px 40px",
          minHeight: "100vh",
          maxWidth: `calc(100vw - ${SIDEBAR_W}px)`,
          background: `linear-gradient(180deg, ${C.white} 0%, ${C.surface} 120px)`,
          animation: "fadeUp 0.25s ease-out",
        }}
      >
        {rendrePage()}
      </main>
    </div>
  );
}