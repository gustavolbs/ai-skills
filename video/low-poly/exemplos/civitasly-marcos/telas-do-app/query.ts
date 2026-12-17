import {useEffect,useState} from 'react';
export const REVALIDATE_AFTER_MS=1;
export function useCachedQuery({enabled=true,query}:any){const [data,set]=useState<any>(undefined);useEffect(()=>{if(enabled)Promise.resolve(query()).then(set,()=>{})},[]);const r=async()=>undefined;return{data,error:null,loading:enabled&&data===undefined,refreshing:false,fetching:false,refreshFailed:false,updatedAt:Date.now(),refresh:r,retry:r,setData:set}}
