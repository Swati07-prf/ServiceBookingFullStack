import {createContext,useCallback,useContext,useEffect,useMemo,useState} from "react";
import {api,authApi,TOKEN_KEY} from "../api";
const AuthContext=createContext(null);
export function AuthProvider({children}){
 const [user,setUser]=useState(()=>{try{return JSON.parse(sessionStorage.getItem("slotwise.user"))||null}catch{return null;}});
 const [loading,setLoading]=useState(false);
 const signOut=useCallback(()=>{sessionStorage.removeItem(TOKEN_KEY);sessionStorage.removeItem("slotwise.user");setUser(null);},[]);
 useEffect(()=>{window.addEventListener("slotwise:unauthorized",signOut);return()=>window.removeEventListener("slotwise:unauthorized",signOut);},[signOut]);
 const login=useCallback(async credentials=>{const result=await authApi("/auth/login",credentials);sessionStorage.setItem(TOKEN_KEY,result.access_token);sessionStorage.setItem("slotwise.user",JSON.stringify(result.user));setUser(result.user);return result.user;},[]);
 const register=useCallback(async details=>authApi("/auth/register",details),[]);
 const value=useMemo(()=>({user,loading,login,register,signOut}),[user,loading,login,register,signOut]);
 return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
export function useAuth(){return useContext(AuthContext);}
