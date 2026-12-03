import L from 'leaflet';

export function createBoatDivIcon(color: string, label?: string): L.DivIcon {
  const safeLabel = label ? `<span style="margin-left:4px;font-size:11px;font-weight:800;color:#0F172A;background:rgba(255,255,255,0.92);padding:2px 6px;border-radius:9999px;border:1px solid #CBD5E1;white-space:nowrap;">${label}</span>` : '';
  return L.divIcon({
    className: 'matsya-boat-icon',
    html: `<div style="display:flex;align-items:center;">
      <div style="width:28px;height:28px;border-radius:9999px;background:${color};border:3px solid #FFFFFF;box-shadow:0 2px 6px rgba(15,23,42,0.35);display:flex;align-items:center;justify-content:center;">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 19 21 12 17 5 21 12 2"/></svg>
      </div>
      ${safeLabel}
    </div>`,
    iconSize: [label ? 120 : 28, 28],
    iconAnchor: [14, 14],
  });
}

export function createHarbourDivIcon(label: string): L.DivIcon {
  return L.divIcon({
    className: 'matsya-harbour-icon',
    html: `<div style="display:flex;flex-direction:column;align-items:center;">
      <div style="width:24px;height:24px;border-radius:8px;background:#0F2942;border:2px solid #FFFFFF;box-shadow:0 2px 6px rgba(15,23,42,0.35);display:flex;align-items:center;justify-content:center;">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="5" r="3"/><line x1="12" y1="22" x2="12" y2="8"/><path d="M5 12H2a10 10 0 0 0 20 0h-3"/></svg>
      </div>
      <span style="margin-top:2px;font-size:11px;font-weight:700;color:#0F2942;background:rgba(255,255,255,0.92);padding:1px 6px;border-radius:6px;border:1px solid #CBD5E1;white-space:nowrap;">${label}</span>
    </div>`,
    iconSize: [110, 44],
    iconAnchor: [12, 12],
  });
}
