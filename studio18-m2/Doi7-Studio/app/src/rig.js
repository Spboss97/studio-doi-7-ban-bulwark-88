// Cutout skeletal animation. Bind coordinates are in the original atlas, with a
// pelvis root. Each limb inherits all parent translations and rotations.
const rigs={},royalFrames=[[7,5,340,408],[350,6,350,405],[704,16,358,396],[1064,5,365,409],[1430,7,342,410],[6,421,348,438],[356,421,302,442],[658,444,396,414],[1055,444,377,411],[1430,426,344,445]];
const royalColors=['#8ef4ac','#6edfff','#ffbb67','#47fada','#ff745f','#86e4ff','#baa2ff','#d08aff','#ff853e','#ffcf65'];
function rigParts(k){
 let f=k>=13?royalFrames[k-13]:frames[k], [x,y,w,h]=f,parts=[];
 function bone(id,parent,u,v,xy){parts.push({id,parent,u,v,xy})}
 const root=(u,v)=>bone('body','root',u,v,null);
 const rect=(a,b,c,d)=>[a,b,c,b,c,d,a,d];
 switch(k){
 case 0:
  root(128,151);
  bone('blade','fore',188,108,[176,0,205,0,205,233,179,233,179,127,167,120,167,101,176,98]);
  bone('fore','upper',158,132,[158,116,180,95,187,126,163,144,152,142]);
  bone('upper','body',141,95,[135,95,154,88,168,103,162,140,142,126]);
  bone('head','body',132,80,[70,48,162,16,168,66,145,87,115,82]);
  bone('cloth','body',107,90,[0,52,114,58,123,94,77,159,49,222,0,200]);
  bone('shin','thigh',95,186,rect(47,181,119,235));bone('thigh','root',115,151,[75,166,114,147,135,162,106,191,68,194]);
  bone('shin2','thigh2',153,186,rect(121,181,181,234));bone('thigh2','root',144,154,rect(131,151,172,192));break;
 case 13:
  root(171,250);
  bone('head','body',114,175,[1,3,347,3,347,171,156,153,112,189,51,197]);
  bone('tail','body',279,239,[272,211,345,209,346,327,304,298,275,248]);
  bone('shin','thigh',134,335,[121,325,145,326,136,411,92,411]);
  bone('thigh','root',146,274,[125,273,162,259,153,318,137,341,121,330]);
  bone('shin2','thigh2',101,327,rect(57,321,115,401));bone('thigh2','root',105,263,rect(82,263,115,331));
  bone('knee','back',287,323,[273,323,301,316,342,408,290,412]);bone('back','root',254,262,[246,264,271,244,304,321,279,332]);
  bone('knee2','back2',230,331,rect(178,329,247,403));bone('back2','root',225,274,rect(200,276,248,337));break;
 case 14:
  root(502,292);
  bone('blade','fore',405,176,[380,6,456,6,417,157,410,200,387,403,350,402,381,188]);
  bone('fore','upper',430,195,rect(386,160,438,206));bone('upper','body',463,172,rect(427,159,466,225));
  bone('head','body',480,154,[427,65,568,49,577,123,491,153,447,174,431,145]);
  bone('arm2','body',533,164,[520,153,575,166,606,217,586,329,534,322,542,241]);
  bone('cloth','body',552,199,[528,119,682,87,709,403,577,382,554,258]);break;
 case 15:
  root(877,226);bone('head','body',866,118,rect(834,26,899,124));
  bone('fore','upper',743,213,[707,202,768,195,795,281,722,291]);bone('upper','body',783,121,[708,118,775,70,815,119,769,222,703,212]);
  bone('arm2','body',944,178,[912,114,1057,90,1057,396,923,407]);
  bone('shin','thigh',815,294,[728,293,866,277,832,406,707,406]);bone('thigh','root',837,223,rect(769,223,862,302));
  bone('shin2','thigh2',906,306,rect(869,310,947,390));bone('thigh2','root',896,241,rect(862,240,939,320));break;
 case 16:
  root(1176,327);
  bone('jaw','head',1177,131,[1071,202,1087,140,1160,116,1189,136,1164,181]);
  bone('head','lower',1249,156,[1063,12,1370,2,1396,153,1282,181,1172,112,1062,165]);
  bone('lower','body',1178,285,[1100,52,1388,68,1314,210,1181,297,1112,278]);
  bone('tail','body',1260,350,[1144,407,1194,338,1355,313,1410,324,1402,405]);break;
 case 17:
  root(1594,253);
  bone('blade','arm2',1688,189,[1652,14,1767,16,1767,124,1711,150,1666,294,1654,257]);
  bone('head','body',1580,152,[1526,8,1626,6,1656,143,1590,170,1543,152]);
  bone('fore','upper',1512,190,[1429,130,1528,165,1507,265,1440,309]);
  bone('upper','body',1565,173,[1481,166,1558,140,1580,178,1513,265]);
  bone('arm2','body',1624,178,[1619,147,1709,171,1667,277,1620,216]);bone('cloth','body',1649,269,[1634,242,1773,267,1772,416,1683,370]);break;
 case 18:
  root(164,619);
  bone('blade','fore',65,585,[6,420,71,425,72,558,81,607,58,602,44,541,8,531]);
  bone('fore','upper',103,592,[49,567,109,563,110,611,51,605]);bone('upper','body',127,567,rect(93,545,139,618));
  bone('head','body',150,534,[96,425,221,443,195,523,146,552,117,527]);
  bone('arm2','body',195,566,[183,551,298,619,284,652,220,633,195,601]);
  bone('cloth','body',198,614,[203,592,353,603,359,856,264,808,189,643]);break;
 case 19:
  root(500,694);
  bone('blade','fore',455,507,[352,509,430,483,463,482,435,419,659,419,661,574,594,556,534,545,496,531,478,516,467,529,419,525,360,552]);
  bone('fore','upper',419,561,[402,495,474,479,461,534,431,576,390,571]);
  bone('upper','body',470,613,[394,558,439,549,484,602,447,640,397,601]);
  bone('head','body',508,615,[442,530,537,540,573,574,528,625,472,643,447,607]);
  bone('arm2','body',591,637,[554,581,664,640,661,757,575,748,576,671]);
  bone('shin','thigh',435,750,rect(358,743,464,857));bone('thigh','root',477,691,rect(386,688,482,761));
  bone('shin2','thigh2',591,768,rect(553,764,650,854));bone('thigh2','root',535,697,rect(515,702,607,780));break;
 case 20:
  root(836,667);
  bone('tip','wing',981,573,[914,498,1014,525,1061,594,1054,846,998,774,958,607]);
  bone('wing','body',882,576,[802,448,1070,442,1051,830,942,692,910,589,866,559,826,549]);
  bone('head','body',817,583,[736,541,825,505,856,541,815,595,737,611]);
  bone('blade','fore',790,689,[654,849,655,802,745,677,823,654,838,673,768,734,687,828]);
  bone('fore','upper',855,638,[748,683,862,624,875,647,769,721]);
  bone('upper','body',865,590,[832,572,902,574,882,652,845,657]);
  bone('cloth','body',876,665,[851,641,961,661,1040,849,903,828,839,743]);
  bone('shin','thigh',811,759,rect(729,750,828,853));bone('thigh','root',834,679,rect(779,672,842,759));break;
 case 21:
  root(1256,698);
  bone('tip','wing',1382,544,[1341,467,1432,522,1430,696,1395,708,1358,587]);
  bone('wing','body',1263,600,[1144,455,1384,436,1445,706,1377,704,1265,623,1216,585]);
  bone('wing2','body',1201,572,[1077,462,1177,484,1233,547,1190,590,1081,557]);
  bone('jaw','head',1130,644,[1081,659,1143,625,1159,660,1099,709]);
  bone('head','body',1181,616,[1057,514,1202,524,1221,596,1161,659,1059,674]);
  bone('tail','body',1339,703,[1305,673,1433,697,1428,844,1264,833,1263,788,1359,766]);
  bone('shin','thigh',1255,749,rect(1168,744,1284,852));bone('thigh','root',1267,693,rect(1222,675,1303,755));
  bone('shin2','thigh2',1143,746,rect(1058,743,1169,843));bone('thigh2','root',1189,695,rect(1097,685,1201,750));break;
 case 22:
  root(1597,637);
  bone('blade','fore',1513,648,[1428,852,1428,746,1472,634,1488,615,1566,656,1545,707,1451,852]);
  bone('fore','upper',1528,591,[1486,646,1514,574,1542,585,1532,666]);bone('upper','body',1547,558,rect(1501,536,1563,603));
  bone('head','body',1590,537,rect(1541,429,1632,546));
  bone('arm2','body',1650,554,[1622,532,1685,552,1669,679,1625,656]);
  bone('cloth','body',1667,583,[1642,547,1773,553,1773,854,1684,781,1646,633]);break;
 // Monster skeletons. Pivots are absolute atlas coordinates. Each lower limb
 // follows its upper joint. The draw order leaves torso contours underneath.
 case 1: // wolf
  root(541,149);
  bone('jaw','head',611,138,[598,136,619,137,642,151,635,168,606,158]);
  bone('head','body',572,126,[554,62,639,59,650,165,596,179,563,142]);
  bone('tail','body',485,122,[431,119,493,92,477,152,448,199,427,175]);
  bone('shin','thigh',553,190,[529,181,562,178,592,231,544,233]);
  bone('thigh','root',539,143,[510,139,546,122,566,153,560,185,534,194]);
  bone('shin2','thigh2',591,185,rect(578,180,644,232));
  bone('thigh2','root',580,151,[562,146,599,163,609,190,578,197]);
  bone('knee','back',477,183,[454,168,487,175,480,205,493,226,439,228]);
  bone('back','root',500,151,[460,150,492,130,520,150,475,191,456,173]);
  bone('knee2','back2',509,189,rect(490,187,539,226));
  bone('back2','root',510,161,rect(493,157,520,192));break;
 case 2: // shield guard
  root(766,151);
  bone('blade','fore',816,105,[777,1,849,1,849,163,823,167,796,118,796,82]);
  bone('fore','upper',802,116,[795,86,815,82,832,109,802,138]);
  bone('upper','body',783,86,[781,49,801,72,819,117,789,137]);
  bone('head','body',766,77,[727,15,790,7,789,83,773,91,736,71]);
  bone('arm2','body',721,81,[652,90,691,75,751,104,744,153,738,167,727,184,717,198,705,211,686,226,665,206,650,179]);
  bone('shin','thigh',791,184,[770,181,812,178,850,233,770,233]);
  bone('thigh','root',769,151,[764,136,793,148,818,181,781,194]);
  bone('shin2','thigh2',730,186,rect(658,180,773,233));
  bone('thigh2','root',750,154,rect(703,154,758,193));break;
 case 3: // archer
  root(947,144);
  bone('blade','fore',1016,102,[946,3,1007,1,1050,65,1050,127,1010,183,989,177,1007,96]);
  bone('fore','upper',986,114,[983,94,1024,86,1029,116,977,126]);
  bone('upper','body',971,97,rect(956,93,991,126));
  bone('arm2','body',912,105,[893,90,956,75,964,100,907,129]);
  bone('head','body',950,88,[905,24,965,23,989,82,946,97,913,78]);
  bone('cloth','body',903,109,[856,100,917,96,915,149,889,211,850,211]);
  bone('shin','thigh',985,183,rect(960,179,1030,235));
  bone('thigh','root',960,150,[951,152,966,144,1004,180,981,192]);
  bone('shin2','thigh2',915,195,rect(876,190,952,235));
  bone('thigh2','root',929,158,rect(893,153,952,200));break;
 case 4: // wraith
  root(1131,147);
  bone('head','body',1172,76,[1112,16,1238,10,1224,90,1195,84,1155,69]);
  bone('fore','upper',1205,104,rect(1203,83,1254,136));
  bone('upper','body',1163,100,[1154,74,1211,94,1213,118,1168,137]);
  bone('tip','wing',1097,112,[1049,72,1099,24,1125,68,1090,138,1049,144]);
  bone('wing','body',1150,79,[1074,77,1159,28,1160,92,1076,142]);
  bone('tail','cloth',1119,190,[1076,169,1150,188,1124,243,1054,244]);
  bone('cloth','body',1131,128,[1077,119,1161,143,1192,186,1143,219,1045,212]);break;
 case 5: // druid
  root(129,372);
  bone('blade','fore',200,349,[160,245,243,245,242,320,216,344,208,486,163,486,187,333]);
  bone('fore','upper',174,356,rect(167,334,210,365));
  bone('upper','body',152,337,rect(150,330,177,375));
  bone('head','body',132,327,[31,245,162,245,166,302,137,350,79,314]);
  bone('arm2','body',97,342,[3,305,104,324,113,359,64,408,8,414]);
  bone('tail','cloth',58,423,[4,387,94,418,68,486,0,485]);
  bone('cloth','body',113,361,[8,359,117,350,143,456,103,484,8,474]);break;
 case 6: // raven
  root(373,397);
  bone('head','body',400,372,[390,347,474,342,464,413,421,392,400,399]);
  bone('tip','wing',316,332,[247,246,316,252,345,327,302,378,245,372]);
  bone('wing','body',369,377,[303,279,354,259,387,339,394,372,351,396,281,373]);
  bone('tip2','wing2',455,321,[433,251,510,251,510,370,436,348]);
  bone('wing2','body',382,369,[364,346,448,264,466,335,433,354,382,380]);
  bone('tail','body',345,404,[247,415,355,393,352,446,303,477,246,480]);
  bone('thigh','root',367,411,rect(345,416,401,476));
  bone('thigh2','root',397,403,rect(386,408,452,462));break;
 case 7: // skeletal swordsman
  root(589,397);
  bone('blade','fore',517,412,[481,383,516,384,618,472,615,490,504,436]);
  bone('fore','upper',535,374,[480,405,525,354,553,372,531,423]);
  bone('upper','body',558,332,[507,353,548,310,581,331,534,382]);
  bone('head','body',608,336,[543,249,662,252,667,318,621,348,582,334]);
  bone('arm2','body',645,355,[619,360,651,322,716,346,711,473,630,439]);
  bone('shin','thigh',629,452,rect(609,440,694,493));
  bone('thigh','root',603,397,rect(601,380,650,453));
  bone('shin2','thigh2',541,448,[493,440,559,430,554,462,524,497,491,497]);
  bone('thigh2','root',569,404,[515,423,556,396,589,395,550,462]);break;
 case 8: // swamp toad
  root(853,411);
  bone('jaw','head',903,365,[894,363,960,346,970,364,944,386,910,394]);
  bone('head','body',860,363,[823,301,950,278,973,330,965,432,878,429,849,396]);
  bone('shin','thigh',873,446,[848,445,881,430,924,482,868,487]);
  bone('thigh','root',850,404,[817,396,852,388,882,446,848,464,823,451]);
  bone('shin2','thigh2',947,432,rect(918,425,989,489));
  bone('thigh2','root',922,395,rect(911,385,971,444));
  bone('knee','back',754,447,rect(718,439,828,485));
  bone('back','root',794,405,[721,410,793,375,818,414,800,450,729,456]);
  bone('tail','body',798,332,[741,281,806,284,826,328,772,379]);break;
 case 9: // bat
  root(1115,381);
  bone('head','body',1126,371,[1108,346,1158,320,1198,381,1167,440,1128,404]);
  bone('tip','wing',1045,311,[946,244,1081,244,1086,301,1055,381,978,405]);
  bone('wing','body',1117,367,[1006,242,1118,241,1137,349,1107,417,1004,438,1003,368]);
  bone('tip2','wing2',1215,309,[1158,249,1256,244,1256,391,1210,350]);
  bone('wing2','body',1174,368,[1145,344,1160,264,1256,269,1256,426,1182,430]);
  bone('tail','body',1106,416,[1056,432,1092,385,1124,408,1122,456,1065,478]);break;
 case 10: // mounted knight
  root(146,643);
  bone('tip','wing',205,518,[177,495,260,487,239,548,171,549]);
  bone('wing','body',154,573,[60,491,259,490,239,563,167,572]);
  bone('head','body',219,610,[207,580,259,556,268,640,237,660,213,628]);
  bone('upper','body',142,572,[75,500,163,507,170,588,147,612,104,610]);
  bone('cloth','upper',113,564,[2,542,104,530,126,568,77,615,0,639]);
  bone('tail','body',76,650,[0,642,71,619,77,661,0,725]);
  bone('shin','thigh',224,690,rect(190,685,250,735));
  bone('thigh','root',192,649,[177,650,211,637,247,686,208,704]);
  bone('shin2','thigh2',187,702,rect(154,695,201,745));
  bone('thigh2','root',165,650,rect(155,657,206,708));
  bone('knee','back',59,700,rect(14,695,68,744));
  bone('back','root',80,650,rect(20,644,90,708));
  bone('knee2','back2',84,695,rect(73,690,130,746));
  bone('back2','root',89,660,rect(81,646,135,699));break;
 case 11: // wildfire spirit
  root(395,618);
  bone('head','body',437,595,[417,500,501,512,498,650,461,663,417,625]);
  bone('tip','wing',345,547,[278,506,345,496,371,571,282,602]);
  bone('wing','body',412,586,[322,501,421,496,433,572,401,600,327,597]);
  bone('tip2','wing2',338,677,[278,684,351,647,359,728,272,737]);
  bone('wing2','body',405,638,[305,663,400,603,442,634,370,703,312,725]);
  bone('tail','body',388,615,[273,582,369,577,392,620,339,661,265,653]);break;
 case 12: // spider
  root(624,642);
  bone('jaw','head',668,685,rect(636,676,695,723));
  bone('head','body',656,642,[613,588,688,608,705,704,638,726,615,674]);
  bone('tip','wing',510,658,[473,635,518,624,537,646,514,720,471,749]);
  bone('wing','body',573,607,[481,632,541,587,594,590,563,642,518,672]);
  bone('tip2','wing2',731,663,[712,633,756,633,756,741,711,741]);
  bone('wing2','body',678,607,[661,572,734,594,743,654,708,662,692,628]);
  bone('shin','thigh',553,682,[527,660,570,665,579,738,516,744]);
  bone('thigh','root',595,627,[542,633,598,599,612,648,559,694,525,672]);
  bone('shin2','thigh2',706,648,rect(683,646,731,739));
  bone('thigh2','root',662,602,rect(660,589,710,670));
  bone('knee','back',590,668,rect(560,658,623,742));
  bone('back','root',617,628,rect(574,613,620,682));break;
 }
 return {f,parts}
}
let bonesOn=false;
// Nonrectangular shared atlas cells. The same clipped tile is used for UI
// tokens, bootstrapping the rig and the bestiary. Cache once per family.
const unitTiles={};
const unitEdges={
 6:[248,252,507,252,507,340,482,384,482,480,248,480],
 7:[492,373,529,309,530,250,710,250,710,497,492,497],
 8:[715,280,946,280,966,299,976,330,985,487,715,487],
 9:[950,252,1254,252,1254,478,1012,478,983,305,950,285],
 10:[0,492,266,492,266,675,251,746,0,746],
 11:[269,485,484,485,503,507,503,613,471,661,471,739,269,739],
 12:[480,652,529,591,553,545,752,545,752,741,480,741]
};
function unitTile(k){
 if(unitTiles[k])return unitTiles[k];
 const [x,y,w,h]=frames[k],tile=document.createElement('canvas');
 tile.width=w;tile.height=h;
 let p=tile.getContext('2d'),line=unitEdges[k];
 p.translate(-x,-y);
 if(line){
  p.beginPath();for(let i=0;i<line.length;i+=2)p.lineTo(line[i],line[i+1]);
  p.closePath();p.clip()
 }
 p.drawImage(art.units,0,0);
 return unitTiles[k]=tile
}
function binding(k){
 const {f,parts}=rigParts(k),[x,y,w,h]=f,src=k>=13?art.boss:art.units;
 const surface=(a,b)=>{let c=document.createElement('canvas');c.width=a;c.height=b;return c};
 let unassigned=surface(w,h),g=unassigned.getContext('2d');
 if(k>0&&k<=12)g.drawImage(unitTile(k),0,0);
 else g.drawImage(src,x,y,w,h,0,0,w,h);
 // Alpha test when binding the atlas. Suppress near-invisible halos at cutout borders.
 let rgba=g.getImageData(0,0,w,h);
 for(let i=3;i<rgba.data.length;i+=4)if(rgba.data[i]<34)rgba.data[i]=0;
 g.putImageData(rgba,0,0);
 for(let b of parts){
  if(!b.xy){b.s=unassigned;b.x=x;b.y=y;continue}
  let xx=b.xy.filter((q,i)=>!(i%2)),yy=b.xy.filter((q,i)=>i%2);
  b.x=Math.floor(Math.min(...xx))-1;b.y=Math.floor(Math.min(...yy))-1;
  b.s=surface(Math.ceil(Math.max(...xx)-b.x)+2,Math.ceil(Math.max(...yy)-b.y)+2);
  let path=new Path2D();for(let i=0;i<xx.length;i++)path.lineTo(xx[i],yy[i]);path.closePath();
  let p=b.s.getContext('2d');p.translate(-b.x,-b.y);p.clip(path);p.drawImage(unassigned,x,y);
  if((k>=13||k===0)&&b.id!=="blade"){
   // The underlap is limited to seams with actual skin on both sides.
   let band=surface(w,h),r=band.getContext('2d'),width=Math.ceil(h*.094);
   r.translate(-x,-y);r.lineWidth=width;r.lineJoin='round';r.stroke(path);
   r.globalCompositeOperation='source-in';r.drawImage(unassigned,x,y);
   let mask=surface(w,h),m=mask.getContext('2d');m.drawImage(unassigned,0,0);m.translate(-x,-y);m.globalCompositeOperation='destination-out';m.fill(path);
   r.globalCompositeOperation='destination-in';
   for(let side of [mask,b.s]){
    let bleed=surface(w,h),bp=bleed.getContext('2d');
    let px=side===mask?0:b.x-x,py=side===mask?0:b.y-y;
    for(let n=0;n<8;n++)bp.drawImage(side,px+Math.round(width*.38*Math.cos(n*TAU/8)),py+Math.round(width*.38*Math.sin(n*TAU/8)));
    r.drawImage(bleed,x,y)
   }
   b.band=band;
  }
  g.save();g.translate(-x,-y);g.globalCompositeOperation='destination-out';g.fill(path);g.restore();
  if(k>0&&k<=12&&b.id!=='blade'){
   // Cache the hidden underlap, never allocate either layer in a game tick.
   let seal=surface(b.s.width,b.s.height),z=seal.getContext('2d');
   z.translate(-b.x,-b.y);z.lineWidth=h*.07;z.lineJoin='round';z.stroke(path);
   z.globalCompositeOperation='source-in';z.drawImage(b.s,b.x,b.y);
   // Retain a seam only where both sides carry opaque pixels. Otherwise
   // detached toes, wing tips and cloth edges are left behind in mid-air.
   let left=surface(b.s.width,b.s.height),q=left.getContext('2d');
   for(let j=0;j<4;j++)q.drawImage(unassigned,x-b.x+Math.round(h*.032*Math.cos(j*TAU/4)),y-b.y+Math.round(h*.032*Math.sin(j*TAU/4)));
   z.globalCompositeOperation='destination-in';z.drawImage(left,b.x,b.y);
   g.drawImage(seal,b.x-x,b.y-y);
  }
 }
 let index=Object.fromEntries(parts.map(b=>[b.id,b]));
 return rigs[k]={parts,index,f}
}
function relicIcon(c,id,x,y,s,angle=0){
 let col=id%5,row=Math.floor(id/5),w=art.gear.width/5,h=art.gear.height/4;
 c.save();c.translate(x,y);c.rotate(angle);
 c.drawImage(art.gear,col*w+3,row*h+4,w-6,h-8,-s/2,-s/2,s,s);c.restore()
}
function articulated(c,e,m,k,x,y,size,dir,debug=false){
 if(m===e.hero)k=0;
 let {f,parts,index}=rigs[k]||binding(k),[u,v,w,h]=f,scale=size/h,d=poseFrame(e,m),king=!!m.boss;
 let ordinary=!king&&m!==e.hero,gain=king?.81:ordinary?.86:1;
 const root={x:u+w/2,y:v+.67*h,theta:0},joints={root};
 function solve(id){
  if(joints[id])return joints[id];let b=index[id],parent=solve(b.parent),base=index[b.parent]||{u:root.x,v:root.y},x=b.u-base.u,y=b.v-base.v;
  let a=parent.theta,r=(d.angle[id]||0)*rad*gain;
  if(k===7&&id==='upper')r*=.77;
  if(k===8&&id==='head')r*=.64;
  if(k===12&&(id==='tip'||id==='tip2'))r*=.58;
  if(k===16&&id==='tail')r*=.34;
  if(k===18&&id==='cloth')r*=.65;
  if(k===21&&['wing','wing2','head'].includes(id))r*=.78;
  if(k===20&&id==='cloth')r*=.61;
  if(k===14&&id==='blade')r*=.51;
  if(k===19&&id==='head')r*=.44;
  if(k===0&&id==='cloth')r*=.62;
  if(k===13&&id==='head')r*=.65;
  return joints[id]={x:parent.x+x*Math.cos(a)-y*Math.sin(a),y:parent.y+x*Math.sin(a)+y*Math.cos(a),theta:a+r}
 }
 for(let p of parts)solve(p.id);
 c.save();c.translate(x+d.dive*dir,y+d.drop);c.scale((king?-dir:dir)*scale,scale);c.translate(-u-w/2,-v-h);
 if(king)royalHalo(c,joints,m,e.age,d,h);
 // Articulated overlap follows both parent and child at the cut edge.
 for(let b of parts)if(b.band){
  let j=joints[b.id],p=joints[b.parent==='root'?'body':b.parent],base=index[b.parent==='root'?'body':b.parent];
  let dx=b.u-base.u,dy=b.v-base.v,px=p.x+dx*Math.cos(p.theta)-dy*Math.sin(p.theta),py=p.y+dx*Math.sin(p.theta)+dy*Math.cos(p.theta);
  let n=Math.min(6,1+Math.ceil(Math.abs(j.theta-p.theta)*4+Math.hypot(j.x-px,j.y-py)*.03));
  for(let i=0;i<n;i++){
   let z=i/n;c.save();c.translate(px+(j.x-px)*z,py+(j.y-py)*z);c.rotate(p.theta+z*(j.theta-p.theta));c.drawImage(b.band,u-b.u,v-b.v);c.restore()
  }
 }
 // Padded joints keep the moving layers connected even during the deepest wind-up.
 for(let b of parts){
  if(ordinary||!b.xy||!['head','fore','upper','arm2','shin','shin2','thigh','thigh2','lower','wing','jaw','cloth','back','knee','tail'].includes(b.id))continue;
  const j=joints[b.id];let r=Math.min(b.s.width,b.s.height)*.17;
  c.save();c.translate(j.x,j.y);c.rotate(j.theta);c.beginPath();c.arc(0,0,Math.min(h*.07,r),0,TAU);c.clip();c.drawImage(king?art.boss:art.units,-b.u,-b.v);c.restore()
 }
 for(const b of parts){
  const j=joints[b.id];c.save();c.translate(j.x,j.y);c.rotate(j.theta);
  if(b.id==='blade'&&k===18){
   c.beginPath();c.moveTo(1,0);c.lineTo(60,213);c.strokeStyle='#162857';c.lineWidth=10;c.stroke();c.lineWidth=3;c.strokeStyle='#84bff4';c.stroke();
  }
  if(b.id==='blade'&&k===0&&e.s.kit.slots[0]>=0){
   let id=e.s.kit.slots[0];
   c.fillStyle='#3e2d27';c.fillRect(-5,-92,10,158);c.fillStyle='#e6ba72';c.fillRect(-4,-92,3,154);
   // Green Tide Fang is the only weapon painted with its point down.
   relicIcon(c,id,0,-68,144,id===3?Math.PI*.75:-Math.PI*.25);
   c.drawImage(art.units,167,97,36,27,-21,-11,36,27)
  }else c.drawImage(b.s,b.x-b.u,b.y-b.v);
  c.restore()
 }
 if(ordinary)insignia(c,m,joints,h,e.age,d);else if(!king)cloakRibbon(c,joints,m,e.age,d);
 if(debug){
  c.lineCap='round';
  for(let b of parts){
   let j=joints[b.id],p=joints[b.parent];c.beginPath();c.moveTo(p.x,p.y);c.lineTo(j.x,j.y);
   if(b.id==='blade'){
    let t=k===0?[0,-98]:k===19?[114,-23]:k===22?[-72,193]:k===20?[-108,125]:[0,-120];
    c.lineTo(j.x+t[0]*Math.cos(j.theta)-t[1]*Math.sin(j.theta),j.y+t[0]*Math.sin(j.theta)+t[1]*Math.cos(j.theta))
   }
   c.lineWidth=4.5/scale;c.strokeStyle='#05131be6';c.stroke();c.lineWidth=2/scale;c.strokeStyle='#67fff0';c.stroke()
  }
  for(let j of Object.values(joints)){c.beginPath();c.arc(j.x,j.y,3.1/scale,0,TAU);c.fillStyle='#ffde82';c.fill();c.strokeStyle='#041827';c.lineWidth=1/scale;c.stroke()}
 }
 c.restore();return joints
}
function gem(c,x,y,r,fill,n=4){
 c.save();c.translate(x,y);c.beginPath();
 for(let j=0;j<n*2;j++){let b=j*Math.PI/n,s=j%2?r*.4:r;c.lineTo(Math.sin(b)*s,Math.cos(b)*s)}c.closePath();c.fillStyle=fill;c.fill();c.restore()
}
// Cache the two small icons once. Their motion is derived from the battle clock,
// so a pause freezes both the orbit and the pickup effect without touching saves.
const lootEmblems={};
function bonusEmblem(kind){
 if(lootEmblems[kind])return lootEmblems[kind];
 const herb=kind==='herb',cv=document.createElement('canvas');
 cv.width=cv.height=128;
 const c=cv.getContext('2d');c.scale(2,2);c.translate(32,32);
 const glow=c.createRadialGradient(0,0,3,0,0,30);
 glow.addColorStop(0,herb?'#dfff91dd':'#7af3ffeb');
 glow.addColorStop(.42,herb?'#a8ff745e':'#49dbff91');
 glow.addColorStop(1,herb?'#42b46100':'#1eaaff00');
 c.fillStyle=glow;c.fillRect(-31,-31,62,62);
 const edge=c.createLinearGradient(0,-11,0,13);
 edge.addColorStop(0,'#fff6b7');edge.addColorStop(.42,'#ffc86e');edge.addColorStop(1,'#b66b33');
 c.beginPath();c.arc(0,0,11.8,0,TAU);c.fillStyle='#0a1a29';c.fill();c.strokeStyle=edge;c.lineWidth=1.6;c.stroke();
 if(herb){
  c.lineCap='round';c.beginPath();c.moveTo(-3,8);c.quadraticCurveTo(-3,3,3,-6);
  c.strokeStyle='#c2ff8e';c.lineWidth=1.6;c.stroke();
  for(let i=0;i<3;i++){
   c.save();c.translate(i===0?-2:i===1?0:1,i===0?5:i===1?0:-3);
   c.rotate(i===0?.3:i===1?2.91:-.34);c.scale(i===2?.75:1,i===1?-1:1);
   c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(1,-6,9,-6);c.quadraticCurveTo(8,0,0,0);
   c.fillStyle=i===0?'#51e19c':'#adfa6d';c.fill();
   c.beginPath();c.moveTo(0,0);c.lineTo(6,-4);c.strokeStyle='#edffbd';c.lineWidth=.8;c.stroke();c.restore()
  }
  c.fillStyle='#f3ffbf';c.fillRect(-1,-18,2,7);c.fillRect(-3.5,-15.5,7,2)
 }else{
  const pearl=c.createRadialGradient(-3,-4,1,0,0,11);
  pearl.addColorStop(0,'#f5fbff');pearl.addColorStop(.38,'#58e7ff');pearl.addColorStop(.87,'#204aa6');pearl.addColorStop(1,'#6df0ff');
  c.beginPath();c.arc(0,0,10,0,TAU);c.fillStyle=pearl;c.fill();
  gem(c,0,-2,7.6,'#ffffff');gem(c,6,-10,4,'#fff6ad')
 }
 return lootEmblems[kind]=cv
}
function groundBonus(e){
 const t=e.age,motion=typeof displayOptions!=='function'||displayOptions().effects;
 const cam=arenaCamera(e);
 for(const p of e.rec.bonus||[]){
  if(p.x<cam.x-36||p.x>cam.x+W+36||p.y<cam.y-40||p.y>cam.y+H+65)continue;
  const herb=p.kind==='herb',hue=herb?'#bdff83':'#82efff';
  const cycle=(motion?t*.0038:0)+p.id*2.38,x=p.x,y=p.y-18+(motion?3*Math.sin(cycle):0);
  circle(x,p.y+2,12,'#0a1228bb',hue+'96',1,.34);
  ctx.drawImage(bonusEmblem(p.kind),x-32,y-32,64,64);
  if(motion)for(let i=0;i<3;i++){
   const u=(cycle/TAU+i/3)%1,a=u*TAU+i*2.4;
   gem(ctx,x+Math.cos(a)*(15+3*u),y+15-38*u+Math.sin(a)*6,3.2*Math.sin(u*Math.PI),hue)
  }
 }
 if(!motion)return;
 for(const f of e.fx){
  if(!f.pickup&&!(f.type==='heal'&&f.r===30&&String(f.msg).startsWith('+ ')))continue;
  const u=clamp(1-f.ttl/f.life,0,1),hue=f.pickup==='herb'?'#baff83':f.pickup==='orb'?'#85faff':'#ffdf87';
  ctx.save();ctx.globalAlpha=1-u;
  circle(f.x,f.y,13+42*ease(u),null,hue,2.4*(1-u)+.1,.46);
  for(let j=0;j<8;j++){
   const a=j*TAU/8+u*.8,r=13+29*Math.sin(u*Math.PI);
   gem(ctx,f.x+Math.cos(a)*r,f.y-11-46*u+Math.sin(a)*r*.63,(1-u)*5.7,hue)
  }
  ctx.restore()
 }
}
function groundFX(e){
 groundBonus(e);
 let t=e.age,d=e.world.design.S06,b=e.boss;
 for(let p of e.rec.drops){
  let x=p.x,y=p.y-16+Math.sin(t/270+p.x)*5,hue=(p.bit===1?(d.skill==='jade'?'#7effbd':'#88efff'):p.bit===2?(d.ore==='rose'?'#ff98a0':'#ce97ff'):d.gear==='gold'?'#ffdc6c':'#ffae42');
  circle(x,p.y,19,'#0c162cbb',hue,1.5,.45);let g=ctx.createLinearGradient(x,y-47,x,p.y);g.addColorStop(0,hue+'00');g.addColorStop(1,hue+'8a');ctx.fillStyle=g;ctx.fillRect(x-7,y-55,14,84);
  if(d.halo==='star')gem(ctx,x,y,26,hue+'55',6);else circle(x,y,18,'#051728bf',hue,1);
  if(p.bit===4)relicIcon(ctx,relicId(e.def.id),x,y,43);else{gem(ctx,x,y,14,hue,p.bit===1?4:5);gem(ctx,x,y,6,'#ffffff')}
 }
 if(!b?.hp)return;
 const c=royalColors[b.id-1],f=e.world.design.G06,r=b.cast?77+Math.sin(t/145)*7:55;
 ctx.save();ctx.translate(b.x,b.y);ctx.scale(1,.57);ctx.rotate(t*.00084);
 circle(0,0,r,c+'16',c+'92',1.8);circle(0,0,r*.86,null,c+'6a',2);
 let n={star:5,diamond:4,hex:6}[f.sigil];
 ctx.beginPath();for(let i=0;i<=n;i++){let a=i*TAU*(n===5?2:1)/n;ctx.lineTo(r*Math.cos(a),r*Math.sin(a))}ctx.strokeStyle=c+'ae';ctx.lineWidth=1.5;ctx.stroke();
 for(let i=0;i<12;i++){
  let a=i*TAU/12;gem(ctx,r*Math.cos(a),r*Math.sin(a),i%3?4:8,c,{spark:4,rune:6,shard:3}[f.orbit])
 }
 ctx.restore();
 if((b.lift||0)>4||b.dash>0||b.cast?.hops.some(q=>!q.done&&b.cast.t>=q.start)){
  ctx.save();b.trail.forEach((q,i)=>{ctx.globalAlpha=.04+i*.046;character(ctx,b.kind+1,q.x,q.y-q.lift,141,Math.cos(b.aim)>0?1:-1)});ctx.restore()
 }
}
function drawLane(z){
 let w=z.r,l=z.length,frac=1-z.t/z.max;
 ctx.save();ctx.translate(z.x,z.y);ctx.rotate(z.angle);
 ctx.fillStyle='#e53b364d';ctx.fillRect(-l,-w,2*l,2*w);
 ctx.strokeStyle='#ffb774';ctx.lineWidth=2;ctx.strokeRect(-l,-w,2*l,2*w);
 ctx.fillStyle='#ff9b6660';ctx.fillRect(-l,-w*frac,2*l,2*w*frac);
 ctx.fillStyle='#fff2bc99';for(let x=-l;x<l-14;x+=26)ctx.fillRect(x,-.8,14,1.6);
 ctx.restore()
}
function showImpact(e,f,a){
 const c=royalColors[e.def.chapter-1],style=e.world.design.G06.burst;
 ctx.save();ctx.translate(f.x,f.y);ctx.rotate(f.angle||0);
 if(f.angle!=null){
  ctx.fillStyle=c+'7c';ctx.fillRect(-f.length,-f.r*a,f.length*2,2*f.r*a);
  ctx.fillStyle='#ffffdf';ctx.fillRect(-f.length,-3*a,f.length*2,6*a)
 }
 let n=f.length?Math.floor(f.length/19):10;
 for(let i=0;i<n;i++){
  const phase=(1-a),theta=i*2.4;
  let x=f.length?f.length*(i*2/n-1):Math.cos(theta)*f.r*phase,y=f.length?Math.cos(theta)*f.r:Math.sin(theta)*f.r*phase;
  gem(ctx,x,y-phase*38,5+9*a,c,style==='sun'?7:style==='moon'?4:5)
 }
 circle(0,0,f.r*(1.2-a*.31),c+'44',c,3);ctx.restore()
}


// The 11 houses use unique motifs and colors. Ornament anchors travel with
// the parent bone so capes, crests and pennants follow shoulder movement.
const houseColors=['#72de88','#9cb5ce','#67e0f9','#ff8144','#a29cff','#ffcc63','#ff5068','#7af1ce','#c4ee48','#d791ff','#fff3af'];
const moteHue=({cinder:'#ff895a',frost:'#a3d4ff',spirit:'#76ffd7'})[inkCrew.trail];
const soulHue=({emerald:'#54ffb6',ruby:'#ff996d',cyan:'#76f9ff'})[mobCrew.glow];
function insignia(c,m,joints,h,clock,d){
 const v=m.variant??0,color=houseColors[v],b=joints.body;
 let p=joints.head||b;
 c.save();c.translate(b.x,b.y);c.rotate(b.theta);c.scale(h/200,h/200);
 let atX=0,atY=-4;
 if([0,9,11].includes(m.kind))atX=-25;
 if([5,8].includes(m.kind))atX=7;
 c.translate(atX,atY);c.lineJoin='round';c.lineCap='round';
 if(v!==0){
  let flutter=Math.sin(.008*clock+(m.i??0));
  c.save();c.rotate(flutter*.085);
  c.fillStyle=color+'cc';c.strokeStyle='#120f24';c.lineWidth=3;
  c.beginPath();c.moveTo(-3,-2);
  if(v===1||v===3||inkCrew.banner==='spike'){
   c.lineTo(-24,-32);c.lineTo(-18,-11);c.lineTo(-35,-18);c.lineTo(-22,1);c.lineTo(-5,7)
  }else if(v===7||v===4||inkCrew.banner==='feather'){
   c.quadraticCurveTo(-18,-38,-49,-20+flutter*10);c.lineTo(-34,-19);
   c.lineTo(-39,-14+flutter*10);c.quadraticCurveTo(-18,-18,1,11)
  }else{
   c.quadraticCurveTo(-36,-8,-53,8+flutter*7);c.lineTo(-37,12+flutter*8);c.lineTo(-48,19+flutter*9);c.quadraticCurveTo(-20,3,0,10)
  }
  c.closePath();c.stroke();c.fill();c.restore()
 }
 c.beginPath();c.arc(0,0,10,0,TAU);c.fillStyle='#172137';c.fill();c.strokeStyle=color;c.lineWidth=3;c.stroke();
 if(inkCrew.mark==='chevron'){
  c.strokeStyle='#fffde9';c.beginPath();c.moveTo(-4,2);c.lineTo(0,-4);c.lineTo(4,2);c.stroke()
 }else gem(c,0,0,7,'#fffceb',inkCrew.mark==='star'?6:4);
 c.restore();
 if(v===10||v===5||v===8||v===2){
  c.save();c.translate(p.x,p.y);c.rotate(p.theta);c.scale(h/200,h/200);
  let rise=[0,7,11].includes(m.kind)?-33:[4,6,9].includes(m.kind)?-47:-39;
  c.translate(4,rise);c.strokeStyle='#322532';c.lineWidth=3;c.fillStyle=color;
  c.beginPath();
  if(v===2||v===8){
   c.moveTo(-14,3);c.lineTo(-25,-19);c.lineTo(-2,5);c.lineTo(12,-22);c.lineTo(11,5);
  }else{
   c.moveTo(-15,4);c.lineTo(-20,-14);c.lineTo(-7,-5);c.lineTo(1,-23);c.lineTo(8,-5);c.lineTo(18,-14);c.lineTo(14,4);
  }
  c.closePath();c.stroke();c.fill();gem(c,0,0,4,'#a34336');
  c.restore()
 }
 if(d.anticipation>0.02&&m.ranged){
  const anchor=joints.blade||joints.fore||joints.head||joints.body;
  c.save();c.translate(anchor.x,anchor.y);c.rotate(clock*.004);let r=h*(.04+.09*d.anticipation);
  gem(c,0,0,r,soulHue+'c0',6);gem(c,0,0,.44*r,'#ffffff');c.restore()
 }
}
function cloakRibbon(c,joints,m,t,d){
 let p=joints.cloth,col={amber:'#ffc148',crimson:'#fb4658',ivory:'#fff3c2'}[heroCrew.scarf];
 if(!p)return;
 let u=Math.sin(t*.008)*6,v=Math.cos(t*.011)*5,a=22*(m.strideWeight||0)+d.contact*18;
 c.save();c.translate(p.x,p.y);c.rotate(p.theta);
 c.beginPath();c.moveTo(9,-11);c.quadraticCurveTo(-26,9,-63,-10+u);c.quadraticCurveTo(-93,-16,-107-a,4+v);
 c.lineTo(-89-a,2+v);c.lineTo(-96-a,13+v);c.quadraticCurveTo(-71,5+u,-46,11+u);c.quadraticCurveTo(-27,15+v,12,3);c.closePath();
 c.strokeStyle='#392339';c.lineWidth=3;c.stroke();c.fillStyle=col;c.fill();
 c.beginPath();c.moveTo(0,-3);c.quadraticCurveTo(-25,9,-58,1+u);c.strokeStyle='#fff9daaa';c.lineWidth=2;c.stroke();c.restore()
}
function royalHalo(c,joints,m,t,d,h){
 let p=joints.head||joints.body,col=royalColors[m.id-1];
 c.save();c.translate(p.x,p.y-h*.065);c.scale(h/300,h/300);
 c.globalAlpha=.49+.24*d.anticipation;
 let r=52+m.stage*4;
 c.rotate(t*.00043);c.strokeStyle=col;c.lineWidth=2.3;c.beginPath();c.arc(0,0,r,0,TAU);c.stroke();
 let count=royalCrew.regalia==='rune'?9:royalCrew.regalia==='thorns'?13:24;
 for(let i=0;i<count;i++){
  c.rotate(TAU/count);c.beginPath();c.moveTo(-3,-r+1);
  if(royalCrew.regalia==='rune'){c.lineTo(0,-r+7);c.lineTo(6,-r);c.lineTo(0,-r-11);c.closePath()}
  else if(royalCrew.regalia==='thorns'){c.lineTo(-14,-r-24);c.lineTo(5,-r);}
  else c.lineTo(0,-r-(i%2?7:15));
  c.stroke()
 }
 c.restore()
}
function drawSample(c,world,kind,variant,ms,mode='walk',debug=false){
 const spec=mobInfo(kind,variant),w=c.canvas.width,h=c.canvas.height,t=ms,action=mode==='attack';
 const n=Math.floor(t/1740)%spec.ids.length,u=t%1740,active=action&&u>=280&&u<900;
 const m={kind,variant,skill:spec.ids[n],ranged:spec.ranged,aim:0,i:kind+variant,wind:active?900-u:0,delay:620,
  struck:action&&u>=900?t-u+900:-1000,hp:10,max:10,strideWeight:action?0:1,footPhase:t*.109};
 const e={world,age:t,hero:{}};
 const d=poseFrame(e,m),size=h*([5,8,9,11].includes(kind)?.59:.67),x=w*.49+(action?d.dive*1.1:Math.sin(t*.002)*w*.088),y=h*.87;
 const col=houseColors[variant]||houseColors[0];
 c.save();c.clearRect(0,0,w,h);
 let g=c.createRadialGradient(w*.48,h*.53,4,w*.5,h*.58,w*.59);
 g.addColorStop(0,col+'38');g.addColorStop(.7,'#0c1d31');g.addColorStop(1,'#071222');c.fillStyle=g;c.fillRect(0,0,w,h);
 c.save();c.translate(w*.5,y);c.scale(1,.228);c.strokeStyle=col+'61';c.lineWidth=2.2;
 for(let r of [.38,.35]){c.beginPath();c.ellipse(0,0,w*r,w*r,0,0,TAU);c.stroke()}
 c.rotate(-t*.00032);for(let i=0;i<28;i++){c.rotate(TAU/28);gem(c,0,w*.366,i%7?2.5:6,col+'bb')}
 c.restore();
 c.fillStyle='#0305149d';c.beginPath();c.ellipse(x,y,size*.41,10,0,0,TAU);c.fill();
 if(!action){
  for(let i=0;i<6;i++){
   let a=(t*.0016+i/6)%1;c.fillStyle=col+'7a';c.globalAlpha=1-a;
   c.beginPath();c.arc(x-size*(a*.64+.19),y-a*14+Math.sin(i)*5,1+a*3,0,TAU);c.fill()
  }c.globalAlpha=1
 }
 articulated(c,e,m,kind+1,x,y,size,1,debug);
 if(action&&u>=900&&u<1380){
  let a=(u-900)/480;c.globalAlpha=1-a;
  c.save();c.translate(x+size*.22,y-size*.42);
  const s=m.skill;
  if(['web','snare','cocoon'].includes(s)){
   c.rotate(a*.9);c.strokeStyle='#d3f3ff';c.lineWidth=1.6;
   for(let j=0;j<8;j++){
    c.rotate(Math.PI/4);c.beginPath();c.moveTo(0,0);c.lineTo(size*(a+.28),0);c.stroke()
   }
   for(let r=.24;r<1;r+=.32){
    c.beginPath();
    for(let j=0;j<=8;j++)c.lineTo(Math.cos(j*Math.PI/4)*size*(a+.28)*r,Math.sin(j*Math.PI/4)*size*(a+.28)*r);
    c.stroke()
   }
  }else if(['howl','hunger','sonic','bulwark','shield','shade','chill'].includes(s)){
   c.strokeStyle=col;c.lineWidth=3;
   for(let j=0;j<3;j++){
    c.beginPath();c.arc(size*.05,0,size*(.19+j*.113+a*.58),s==='bulwark'?0:-1.15,s==='bulwark'?TAU:1.15);c.stroke()
   }
  }else if(spec.ranged||s==='feather'){
   let qty=({fan:4,double:2,rain:3,feather:4,wisp:3,spit:3,spiral:8,flare:8,fire:7,ember:2})[s]||1;
   let color=kind===10?'#ff9544':kind===2?'#ffe9aa':soulHue;
   for(let j=0;j<qty;j++){
    c.save();c.rotate((s==='rain'?-.85:-.13)+(qty>5?j*TAU/qty+(s==='spiral'?a:0):(j-(qty-1)/2)*.33));
    c.strokeStyle=color;c.lineWidth=2.5;c.beginPath();c.moveTo(size*a,0);c.lineTo(size*a+size*.36,0);c.stroke();
    gem(c,size*a+size*.36,0,size*.07,color,5);gem(c,size*a+size*.36,0,size*.03,'#fff');c.restore()
   }
  }else{
   c.strokeStyle=col;c.lineWidth=6;c.beginPath();c.arc(0,0,size*(.45+a*.24),-1.3,1.1);c.stroke()
  }c.restore()
 }
 c.restore()
}
