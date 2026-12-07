// Standalone candidate: no gameplay activation until inventory transaction and boss economy integration.
export function setStoneCost(rank,kind){
  if(!Number.isInteger(rank)||rank<5||rank>24)throw new RangeError("Undefined set rank");
  if(!["normal","xp","unique"].includes(kind))throw new RangeError("Unknown set stone type");
  const normal=[16,24,90,180,360][rank-5]??(rank-8)*360;
  // Draft economy: rare unique materials cost 1/6 of normal fragments,
  // rounded upward to five. Unique upgrade requires an existing normal stone.
  if(kind==="unique")return {rank,kind,fragments:Math.ceil(normal/30)*5,requiresNormalStone:true};
  return {rank,kind,fragments:normal,requiresNormalStone:false};
}
