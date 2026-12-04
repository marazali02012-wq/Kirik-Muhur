"""Hash-gated FBX15 patch; let a live blocked tab request a safe handoff retry."""
import hashlib,sys
from pathlib import Path
src,out=map(Path,sys.argv[1:3])
b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='08b69bf794ef6a15eabfc48dea5a35e5582f2a7b3bd51a55bb43a2c5868e9ab6'
pairs=[
("""let kmSaveHandoff = false;
const kmOtherTab =""","""let kmSaveHandoff = false;
let kmSaveRetryDb = null, kmSaveRetryAt = 0, kmSaveWake = null;
const kmSaveLockName = () => KM328_DB + '.' + SAVE_V32 + '.session';
try {
    kmSaveWake = new BroadcastChannel(kmSaveLockName() + '.retry');
    kmSaveWake.onmessage = event => {
        const now = performance.now();
        if (event.data !== 'waiting' || !kmSaveRetryDb || !kmCanWriteSave() || now < kmSaveRetryAt) return;
        kmSaveRetryAt = now + 900;
        void kmYieldSaveSession(kmSaveRetryDb);
    };
} catch (error) {}
const kmOtherTab ="""),
("""    const name = KM328_DB + '.' + SAVE_V32 + '.session';
    return new Promise(resolve => {
        let settled = false;
        const finish = owner => {
            if (settled) return;
            settled = true;
            clearTimeout(timer);
            resolve(owner);
        };
        const timer = setTimeout(() => finish(false), 7000);""","""    const name = kmSaveLockName();
    return new Promise(resolve => {
        let settled = false, ping = null;
        const finish = owner => {
            if (settled) return;
            settled = true;
            clearTimeout(timer);
            if (ping !== null) clearInterval(ping);
            resolve(owner);
        };
        const timer = setTimeout(() => finish(false), 7000);
        const wakeOwner = () => {
            if (!settled && kmSaveWake) {
                try { kmSaveWake.postMessage('waiting'); } catch (error) {}
            }
        };
        if (kmSaveWake) {
            ping = setInterval(wakeOwner, 900);
            wakeOwner();
        }"""),
("""            request.onerror = () => finish(false);
            request.onsuccess = () => {""","""            request.onblocked = () => {
                if (settled || !kmSaveWake) return;
                wakeOwner();
            };
            request.onerror = () => finish(false);
            request.onsuccess = () => {"""),
("""                    kmSaveSession = null;
                    km328Pending = null;""","""                    kmSaveSession = null;
                    kmSaveRetryDb = null;
                    km328Pending = null;"""),
("""            kmSaveHandoff = false;
            state.paused = wasPaused;
            notify('İlerleme kaydedilemedi. Oyun bu sekmede açık kaldı.');
            return;
        }
    }
    kmSaveSession = null;""","""            const first = kmSaveRetryDb !== db;
            kmSaveRetryDb = db;
            kmSaveHandoff = false;
            state.paused = wasPaused;
            if (first) notify('İlerleme kaydedilemedi. Oyun bu sekmede açık kaldı.');
            return;
        }
    }
    kmSaveRetryDb = null;
    kmSaveSession = null;""")
]
for old,new in pairs:
 a,c=old.encode(),new.encode();assert b.count(a)==1,old
 b=b.replace(a,c,1)
back=b
for old,new in reversed(pairs):
 assert back.count(new.encode())==1
 back=back.replace(new.encode(),old.encode(),1)
assert back==src.read_bytes()
out.write_bytes(b)
print(hashlib.sha256(b).hexdigest())
