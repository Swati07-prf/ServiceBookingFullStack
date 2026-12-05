import {Navigate,useLocation} from "react-router-dom";
import {useAuth} from "./AuthContext";
export default function ProtectedRoute({children,requireAdmin=false}){const {user,loading}=useAuth();const location=useLocation();if(loading)return <p role="status">Loading account...</p>;if(!user)return <Navigate to="/login" replace state={{from:location}}/>;if(requireAdmin&&user.role!=="admin")return <Navigate to="/" replace/>;return children;}
