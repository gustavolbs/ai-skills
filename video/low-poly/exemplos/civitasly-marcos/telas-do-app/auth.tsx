import {sessao} from './dados';export const useAuth=()=>({session:sessao,status:'authenticated'});export const AuthProvider=({children}:any)=>children;
