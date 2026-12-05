init="""(()=>{
const k='kirikMuhurQuestFlowV324Test', marker='kirikMuhurV324Fresh', s=Storage.prototype, i=IDBObjectStore.prototype;
const set=s.setItem, rem=s.removeItem, put=i.put, del=i.delete;window.attempts=[];window.deny='';
s.setItem=function(key,v){if(key===marker||key===k){attempts.push(['set',key===k?'local':'marker']);if((key===marker&&deny==='marker')||(key===k&&deny==='dual'))throw new DOMException('QA marker denied','QuotaExceededError');}return set.call(this,key,v)};
s.removeItem=function(key){if(key===marker||key===k){attempts.push(['remove',key===k?'local':'marker']);if(key===k&&(deny==='remove'||deny==='dual'))throw new DOMException('QA removal denied','SecurityError');}return rem.call(this,key)};
i.delete=function(key){if(key===k){attempts.push(['delete','idb']);if(deny==='idb'){const r=del.call(this,key);this.transaction.abort();return r;}}return del.call(this,key)};
i.put=function(v,key){if(key===k)attempts.push(['put','idb']);return put.call(this,v,key)};
window.records=(sample)=>new Promise((resolve,reject)=>{let q=indexedDB.open('kirikMuhurKayit',1);
 q.onupgradeneeded=()=>q.result.createObjectStore('kayit');q.onerror=()=>reject(String(q.error));
 q.onsuccess=()=>{let d=q.result,t=d.transaction('kayit',sample?'readwrite':'readonly'),o=t.objectStore('kayit');
 if(sample){set.call(localStorage,k,sample);rem.call(localStorage,marker);put.call(o,sample,k);}
 const r=o.get(k);t.onabort=()=>reject(String(t.error));t.oncomplete=()=>{d.close();resolve({local:localStorage.getItem(k),marker:localStorage.getItem(marker),idb:r.result??null,ops:[...attempts]});};
 };});
})()"""

