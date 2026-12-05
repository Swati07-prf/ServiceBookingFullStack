import {useEffect} from "react";
export default function Toast({toast,onClose}){useEffect(()=>{if(!toast)return;const id=setTimeout(onClose,3800);return()=>clearTimeout(id);},[toast,onClose]);if(!toast)return null;return <div className={`toast toast-${toast.type||"success"}`} role="status" aria-live="polite">{toast.message}<button aria-label="Dismiss message" onClick={onClose}>x</button></div>;}
