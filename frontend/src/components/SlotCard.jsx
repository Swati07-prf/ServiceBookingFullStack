export function localTime(value){return new Date(value).toLocaleTimeString([], {hour:"numeric",minute:"2-digit"});}
export function localDate(value){return new Date(value).toLocaleDateString([], {weekday:"long",month:"long",day:"numeric"});}
export default function SlotCard({slot,onBook}){return <article className="slot-card"><div><strong>{localTime(slot.starts_at)} - {localTime(slot.ends_at)}</strong><span>{slot.duration_minutes} min | {slot.service_name}</span></div><button className="button" onClick={()=>onBook(slot)}>Book</button></article>;}
