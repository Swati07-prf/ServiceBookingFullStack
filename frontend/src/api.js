const TOKEN_KEY="slotwise.token";
const API_BASE_URL=(import.meta.env.VITE_API_BASE_URL||"").replace(/\/+$/,"");
export class ApiError extends Error { constructor(message,status,fields={}){super(message);this.status=status;this.fields=fields;} }
function normalise(data,status){
 const detail=data?.detail;
 if(Array.isArray(detail)){const fields={};for(const item of detail){const key=item.loc?.at(-1);if(key)fields[key]=item.msg?.replace(/^Value error, /,"")||"Invalid value";}return new ApiError(Object.values(fields)[0]||"Please check the form and try again.",status,fields);}
 return new ApiError(typeof detail==="string"?detail:"Something went wrong. Please try again.",status);
}
export async function api(path,options={}){
 const token=sessionStorage.getItem(TOKEN_KEY);const headers={...(options.body?{"Content-Type":"application/json"}:{}),...(token?{Authorization:`Bearer ${token}`}:{ }),...options.headers};
 let response;try{response=await fetch(`${API_BASE_URL}/api${path}`,{...options,headers});}catch{throw new ApiError("Unable to reach SlotWise. Check your connection.",0);}
 if(response.status===204)return null;let data={};try{data=await response.json();}catch{}
 if(!response.ok){if(response.status===401&&token)window.dispatchEvent(new Event("slotwise:unauthorized"));throw normalise(data,response.status);}
 return data;
}
export function authApi(path,body){return api(path,{method:"POST",body:JSON.stringify(body)});}
export function jsonApi(path,method,body){return api(path,{method,body:JSON.stringify(body)});}
export {TOKEN_KEY};
