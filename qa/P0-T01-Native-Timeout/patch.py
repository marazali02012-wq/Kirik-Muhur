from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()=='b58cdeb84f4a803ad97ccfa15513830e4afd3b510479acbc3679c033f4f72a77'
s=raw.decode('utf-8');a=s.index('function kmWriteSnapshot(snapshot) {');b=s.index('\nfunction km328Open()',a)
s=s[:a]+'''function kmWriteSnapshot(snapshot) {
    return new Promise(resolve => {
        let tx, settled=false;
        const finish = ok => {
            if(settled)return;settled=true;clearTimeout(timer);resolve(ok);
        };
        // Timeout requests cancellation, but only a native terminal event decides the outcome.
        const timer = setTimeout(() => {
            if(settled)return;
            if(!tx){finish(false);return;}
            try { tx.abort(); } catch (error) { /* committed or committing: wait for terminal event */ }
        }, 1800);
        try {
            try { tx = km328Db.transaction(KM328_STORE, 'readwrite', {durability:'strict'}); }
            catch (error) { tx = km328Db.transaction(KM328_STORE, 'readwrite'); }
            tx.oncomplete = () => finish(true);
            tx.onabort = () => finish(false);
            tx.onerror = () => {}; // request error is not itself a terminal transaction event
            const st = tx.objectStore(KM328_STORE);
            st.put(snapshot, SAVE_V32);
            st.delete(KM_RESET_KEY);
            if(typeof tx.commit==='function'){try{tx.commit()}catch(error){}}
        } catch (error) {
            if(!tx){finish(false);return;}
            try { tx.abort(); } catch (abortError) { /* wait for terminal event */ }
        }
    });
}
''' +s[b:];out=s.encode('utf-8');assert hashlib.sha256(out).hexdigest()=='2c5c444ded1d8604586cd7c3c8ef560b79795e49fe8c5703bdb77b23a0396df5';Path(sys.argv[2]).write_bytes(out);print(hashlib.sha256(out).hexdigest())
