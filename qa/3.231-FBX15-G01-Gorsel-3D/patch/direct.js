const KM_G01_F=__F__;
const KM_G01_E=__E__;
const KM_G01_MODEL='__GLB__';
const KM_G01_VIEWS=__VIEWS__;
function kmG01Slot(k){const a=KM_G01_F[k];return a?'<img src="'+a+'" alt="">':'';}
function kmG01Rarity(d){
 const u=d?.slot&&!km3164Star(d)&&KM_G01_E[d.rarity||1];
 return u?'data-km-g01-rarity="'+(d.rarity||1)+'" style="--km-g01-rare:url(\''+u+'\');border-color:'+km3164Color(d)+'!important"':'';
}
function kmG01ModelPanel(d){
 if(d?.slot!=='talisman'||state.gender!=='f')return '';
 return '<div class="km-g01-3d"><img src="'+KM_G01_VIEWS[0]+'" alt="Yeni Yeşim Mühür örnek modeli"><div><b>Yeşim Mühür · 3D tasarım örneği</b><nav aria-label="Model açıları">'+['Ön','Çapraz','Yan','Arka'].map((a,i)=>'<button type="button" data-km-g01-view="'+i+'">'+a+'</button>').join('')+'</nav><a download="Kirik_Muhur_Yesim_Muhur.glb" href="'+KM_G01_MODEL+'">GLB indir</a></div></div>';
}
function kmG01ModelBind(shade){
 const el=shade.querySelector('.km-g01-3d');if(!el)return;
 el.querySelectorAll('[data-km-g01-view]').forEach(b=>b.onclick=()=>{el.querySelector('img').src=KM_G01_VIEWS[Number(b.dataset.kmG01View)]});
}
