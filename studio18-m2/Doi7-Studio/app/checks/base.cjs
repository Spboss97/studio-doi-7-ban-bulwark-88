"use strict";
const ALLOWED={"S06Rig":{"anticipation":["55","65","70"],"lean":["12","16","20"],"wings":["18","23","28"],"stride":["34","42","48"],"cloak":["12","16","20"]},"G06Rig":{"bound":["rear","crouch"],"flight":["fold","spread"],"breath":["bow","recoil"],"coil":["sway","rise"],"eclipse":["overhead","backhand"]},"G05":{"c1":["home","trail"],"c2":["farewell","promise"],"c3":["wall","key"],"c4":["breath","moon"],"c5":["ink","fire"]},"S04":{"ice":["seed","rose"],"iron":["tear","spark"],"crow":["letter","seal"],"ash":["nest","book"],"lost":["face","song"]},"S06":{"skill":["jade","cyan"],"ore":["violet","rose"],"gear":["gold","amber"],"halo":["ring","star"]},"S01":{"vitality":["25","35","45"],"warning":["800","900","1000"],"dodge":["14","18","22"],"ward":["10","12","15"]},"G06":{"sigil":["star","diamond","hex"],"orbit":["spark","rune","shard"],"echo":["3","4","5"],"burst":["sun","moon","crown"]},"S05":{"c6":["bard","weaver"],"c7":["son","apprentice"],"c8":["scout","prince"],"c9":["baker","healer"],"c10":["guard","orphan"]},"S02":{"queen":["crystal","blizzard"],"smith":["forge","bolt"],"raven":["flight","talons"],"dragon":["breath","meteor"],"king":["throne","eclipse"]},"G01":{"radius":["58","72","88"],"blade":["4","5","6"],"wave":["6","7","8"],"heal":["7","8","9"]},"G04":{"hunter":["mercy","oath"],"boat":["child","song"],"mason":["siege","treason"],"diver":["sister","pearl"],"scribe":["names","tax"]},"G02":{"stag":["thorns","bound"],"ferry":["tide","souls"],"stone":["siege","quake"],"serpent":["venom","coil"],"abbot":["cross","bells"]}};
const DEFAULT={"format":"avalon-16","plan":{"G01":{"flask":"42","hit":"15","hp":"120","wave":"3800"},"S01":{"boss":"280","hit":"5","hp":"26","step":"1.8"},"G02":{"archer":"double","druid":"curse","ghost":"drain","hound":"rush","warden":"shield"},"S02":{"eight":"cross","four":"drain","six":"fan","ten":"spiral","two":"fan"},"G04":{"clue":"initial","keepsake":"thimble","place":"chapel"},"S04":{"boatman":"blind","sign":"breath","toll":"shadow"},"G05":{"liar":"abbot","proof":"scar","witness":"smith"},"S05":{"free":"birds","keep":"crown","third":"duet"},"G06":{"crest":"stag","light":"crescent","palette":"midnight"},"S06":{"aura":"amber","cloak":"ivory","weapon":"spear"}},"maps":[{"id":1,"chapter":1,"beat":1,"seed":9420,"hp":26,"damage":5.0,"speed":42.0,"units":[{"id":0,"kind":8,"rank":1,"respawnMs":300000},{"id":1,"kind":1,"rank":1,"respawnMs":300000},{"id":2,"kind":6,"rank":1,"respawnMs":300000},{"id":3,"kind":11,"rank":1,"respawnMs":300000},{"id":4,"kind":4,"rank":1,"respawnMs":300000},{"id":5,"kind":9,"rank":1,"respawnMs":300000},{"id":6,"kind":2,"rank":1,"respawnMs":300000},{"id":7,"kind":7,"rank":1,"respawnMs":300000},{"id":8,"kind":0,"rank":1,"respawnMs":300000},{"id":9,"kind":5,"rank":1,"respawnMs":300000},{"id":10,"kind":10,"rank":1,"respawnMs":300000},{"id":11,"kind":3,"rank":1,"respawnMs":300000}]},{"id":2,"chapter":1,"beat":2,"seed":17339,"hp":27,"damage":5.21,"speed":42.35,"units":[{"id":12,"kind":3,"rank":1,"respawnMs":300000},{"id":13,"kind":8,"rank":1,"respawnMs":300000},{"id":14,"kind":1,"rank":1,"respawnMs":300000},{"id":15,"kind":6,"rank":1,"respawnMs":300000},{"id":16,"kind":11,"rank":1,"respawnMs":300000},{"id":17,"kind":4,"rank":1,"respawnMs":300000},{"id":18,"kind":9,"rank":1,"respawnMs":300000},{"id":19,"kind":2,"rank":1,"respawnMs":300000},{"id":20,"kind":7,"rank":1,"respawnMs":300000},{"id":21,"kind":0,"rank":1,"respawnMs":300000},{"id":22,"kind":5,"rank":1,"respawnMs":300000},{"id":23,"kind":10,"rank":1,"respawnMs":300000}]},{"id":3,"chapter":1,"beat":3,"seed":25258,"hp":29,"damage":5.42,"speed":42.7,"units":[{"id":24,"kind":10,"rank":1,"respawnMs":300000},{"id":25,"kind":3,"rank":1,"respawnMs":300000},{"id":26,"kind":8,"rank":1,"respawnMs":300000},{"id":27,"kind":1,"rank":1,"respawnMs":300000},{"id":28,"kind":6,"rank":1,"respawnMs":300000},{"id":29,"kind":11,"rank":1,"respawnMs":300000},{"id":30,"kind":4,"rank":1,"respawnMs":300000},{"id":31,"kind":9,"rank":1,"respawnMs":300000},{"id":32,"kind":2,"rank":1,"respawnMs":300000},{"id":33,"kind":7,"rank":1,"respawnMs":300000},{"id":34,"kind":0,"rank":1,"respawnMs":300000},{"id":35,"kind":5,"rank":1,"respawnMs":300000}]},{"id":4,"chapter":1,"beat":4,"seed":33177,"hp":31,"damage":5.63,"speed":43.05,"units":[{"id":36,"kind":5,"rank":1,"respawnMs":300000},{"id":37,"kind":10,"rank":1,"respawnMs":300000},{"id":38,"kind":3,"rank":1,"respawnMs":300000},{"id":39,"kind":8,"rank":1,"respawnMs":300000},{"id":40,"kind":1,"rank":1,"respawnMs":300000},{"id":41,"kind":6,"rank":1,"respawnMs":300000},{"id":42,"kind":11,"rank":1,"respawnMs":300000},{"id":43,"kind":4,"rank":1,"respawnMs":300000},{"id":44,"kind":9,"rank":1,"respawnMs":300000},{"id":45,"kind":2,"rank":1,"respawnMs":300000},{"id":46,"kind":7,"rank":1,"respawnMs":300000},{"id":47,"kind":0,"rank":1,"respawnMs":300000}]},{"id":5,"chapter":1,"beat":5,"seed":41096,"hp":33,"damage":5.84,"speed":43.4,"units":[{"id":48,"kind":0,"rank":1,"respawnMs":300000},{"id":49,"kind":5,"rank":1,"respawnMs":300000},{"id":50,"kind":10,"rank":1,"respawnMs":300000},{"id":51,"kind":3,"rank":1,"respawnMs":300000},{"id":52,"kind":8,"rank":1,"respawnMs":300000},{"id":53,"kind":1,"rank":1,"respawnMs":300000},{"id":54,"kind":6,"rank":1,"respawnMs":300000},{"id":55,"kind":11,"rank":1,"respawnMs":300000},{"id":56,"kind":4,"rank":1,"respawnMs":300000},{"id":57,"kind":9,"rank":1,"respawnMs":300000},{"id":58,"kind":2,"rank":1,"respawnMs":300000},{"id":59,"kind":7,"rank":1,"respawnMs":300000}]},{"id":6,"chapter":1,"beat":6,"seed":49015,"hp":35,"damage":6.05,"speed":43.75,"units":[{"id":60,"kind":7,"rank":1,"respawnMs":300000},{"id":61,"kind":0,"rank":1,"respawnMs":300000},{"id":62,"kind":5,"rank":1,"respawnMs":300000},{"id":63,"kind":10,"rank":1,"respawnMs":300000},{"id":64,"kind":3,"rank":1,"respawnMs":300000},{"id":65,"kind":8,"rank":1,"respawnMs":300000},{"id":66,"kind":1,"rank":1,"respawnMs":300000},{"id":67,"kind":6,"rank":1,"respawnMs":300000},{"id":68,"kind":11,"rank":1,"respawnMs":300000},{"id":69,"kind":4,"rank":1,"respawnMs":300000},{"id":70,"kind":9,"rank":1,"respawnMs":300000},{"id":71,"kind":2,"rank":1,"respawnMs":300000}]},{"id":7,"chapter":1,"beat":7,"seed":56934,"hp":36,"damage":6.26,"speed":44.1,"units":[{"id":72,"kind":2,"rank":1,"respawnMs":300000},{"id":73,"kind":7,"rank":1,"respawnMs":300000},{"id":74,"kind":0,"rank":1,"respawnMs":300000},{"id":75,"kind":5,"rank":1,"respawnMs":300000},{"id":76,"kind":10,"rank":1,"respawnMs":300000},{"id":77,"kind":3,"rank":1,"respawnMs":300000},{"id":78,"kind":8,"rank":1,"respawnMs":300000},{"id":79,"kind":1,"rank":1,"respawnMs":300000},{"id":80,"kind":6,"rank":1,"respawnMs":300000},{"id":81,"kind":11,"rank":1,"respawnMs":300000},{"id":82,"kind":4,"rank":1,"respawnMs":300000},{"id":83,"kind":9,"rank":1,"respawnMs":300000}]},{"id":8,"chapter":1,"beat":8,"seed":64853,"hp":38,"damage":6.47,"speed":44.45,"units":[{"id":84,"kind":9,"rank":1,"respawnMs":300000},{"id":85,"kind":2,"rank":1,"respawnMs":300000},{"id":86,"kind":7,"rank":1,"respawnMs":300000},{"id":87,"kind":0,"rank":1,"respawnMs":300000},{"id":88,"kind":5,"rank":1,"respawnMs":300000},{"id":89,"kind":10,"rank":1,"respawnMs":300000},{"id":90,"kind":3,"rank":1,"respawnMs":300000},{"id":91,"kind":8,"rank":1,"respawnMs":300000},{"id":92,"kind":1,"rank":1,"respawnMs":300000},{"id":93,"kind":6,"rank":1,"respawnMs":300000},{"id":94,"kind":11,"rank":1,"respawnMs":300000},{"id":95,"kind":4,"rank":1,"respawnMs":300000}]},{"id":9,"chapter":1,"beat":9,"seed":72772,"hp":40,"damage":6.68,"speed":44.8,"units":[{"id":96,"kind":4,"rank":1,"respawnMs":300000},{"id":97,"kind":9,"rank":1,"respawnMs":300000},{"id":98,"kind":2,"rank":1,"respawnMs":300000},{"id":99,"kind":7,"rank":1,"respawnMs":300000},{"id":100,"kind":0,"rank":1,"respawnMs":300000},{"id":101,"kind":5,"rank":1,"respawnMs":300000},{"id":102,"kind":10,"rank":1,"respawnMs":300000},{"id":103,"kind":3,"rank":1,"respawnMs":300000},{"id":104,"kind":8,"rank":1,"respawnMs":300000},{"id":105,"kind":1,"rank":1,"respawnMs":300000},{"id":106,"kind":6,"rank":1,"respawnMs":300000},{"id":107,"kind":11,"rank":1,"respawnMs":300000}]},{"id":10,"chapter":1,"beat":10,"seed":80691,"hp":42,"damage":6.89,"speed":45.15,"units":[{"id":108,"kind":11,"rank":1,"respawnMs":300000},{"id":109,"kind":4,"rank":1,"respawnMs":300000},{"id":110,"kind":9,"rank":1,"respawnMs":300000},{"id":111,"kind":2,"rank":1,"respawnMs":300000},{"id":112,"kind":7,"rank":1,"respawnMs":300000},{"id":113,"kind":0,"rank":1,"respawnMs":300000},{"id":114,"kind":5,"rank":1,"respawnMs":300000},{"id":115,"kind":10,"rank":1,"respawnMs":300000},{"id":116,"kind":3,"rank":1,"respawnMs":300000},{"id":117,"kind":8,"rank":1,"respawnMs":300000},{"id":118,"kind":1,"rank":1,"respawnMs":300000},{"id":119,"kind":6,"rank":1,"respawnMs":300000}],"boss":{"id":1,"hp":280,"damage":15,"phases":2,"respawn":false,"endsChapter":true}},{"id":11,"chapter":2,"beat":1,"seed":88610,"hp":44,"damage":7.1,"speed":45.5,"units":[{"id":120,"kind":7,"rank":2,"respawnMs":300000},{"id":121,"kind":0,"rank":2,"respawnMs":300000},{"id":122,"kind":5,"rank":2,"respawnMs":300000},{"id":123,"kind":10,"rank":2,"respawnMs":300000},{"id":124,"kind":3,"rank":2,"respawnMs":300000},{"id":125,"kind":8,"rank":2,"respawnMs":300000},{"id":126,"kind":1,"rank":2,"respawnMs":300000},{"id":127,"kind":6,"rank":2,"respawnMs":300000},{"id":128,"kind":11,"rank":2,"respawnMs":300000},{"id":129,"kind":4,"rank":2,"respawnMs":300000},{"id":130,"kind":9,"rank":2,"respawnMs":300000},{"id":131,"kind":2,"rank":2,"respawnMs":300000}]},{"id":12,"chapter":2,"beat":2,"seed":96529,"hp":45,"damage":7.31,"speed":45.85,"units":[{"id":132,"kind":2,"rank":2,"respawnMs":300000},{"id":133,"kind":7,"rank":2,"respawnMs":300000},{"id":134,"kind":0,"rank":2,"respawnMs":300000},{"id":135,"kind":5,"rank":2,"respawnMs":300000},{"id":136,"kind":10,"rank":2,"respawnMs":300000},{"id":137,"kind":3,"rank":2,"respawnMs":300000},{"id":138,"kind":8,"rank":2,"respawnMs":300000},{"id":139,"kind":1,"rank":2,"respawnMs":300000},{"id":140,"kind":6,"rank":2,"respawnMs":300000},{"id":141,"kind":11,"rank":2,"respawnMs":300000},{"id":142,"kind":4,"rank":2,"respawnMs":300000},{"id":143,"kind":9,"rank":2,"respawnMs":300000}]},{"id":13,"chapter":2,"beat":3,"seed":104448,"hp":47,"damage":7.52,"speed":46.2,"units":[{"id":144,"kind":9,"rank":2,"respawnMs":300000},{"id":145,"kind":2,"rank":2,"respawnMs":300000},{"id":146,"kind":7,"rank":2,"respawnMs":300000},{"id":147,"kind":0,"rank":2,"respawnMs":300000},{"id":148,"kind":5,"rank":2,"respawnMs":300000},{"id":149,"kind":10,"rank":2,"respawnMs":300000},{"id":150,"kind":3,"rank":2,"respawnMs":300000},{"id":151,"kind":8,"rank":2,"respawnMs":300000},{"id":152,"kind":1,"rank":2,"respawnMs":300000},{"id":153,"kind":6,"rank":2,"respawnMs":300000},{"id":154,"kind":11,"rank":2,"respawnMs":300000},{"id":155,"kind":4,"rank":2,"respawnMs":300000}]},{"id":14,"chapter":2,"beat":4,"seed":7638,"hp":49,"damage":7.73,"speed":46.55,"units":[{"id":156,"kind":4,"rank":2,"respawnMs":300000},{"id":157,"kind":9,"rank":2,"respawnMs":300000},{"id":158,"kind":2,"rank":2,"respawnMs":300000},{"id":159,"kind":7,"rank":2,"respawnMs":300000},{"id":160,"kind":0,"rank":2,"respawnMs":300000},{"id":161,"kind":5,"rank":2,"respawnMs":300000},{"id":162,"kind":10,"rank":2,"respawnMs":300000},{"id":163,"kind":3,"rank":2,"respawnMs":300000},{"id":164,"kind":8,"rank":2,"respawnMs":300000},{"id":165,"kind":1,"rank":2,"respawnMs":300000},{"id":166,"kind":6,"rank":2,"respawnMs":300000},{"id":167,"kind":11,"rank":2,"respawnMs":300000}]},{"id":15,"chapter":2,"beat":5,"seed":15557,"hp":51,"damage":7.94,"speed":46.9,"units":[{"id":168,"kind":11,"rank":2,"respawnMs":300000},{"id":169,"kind":4,"rank":2,"respawnMs":300000},{"id":170,"kind":9,"rank":2,"respawnMs":300000},{"id":171,"kind":2,"rank":2,"respawnMs":300000},{"id":172,"kind":7,"rank":2,"respawnMs":300000},{"id":173,"kind":0,"rank":2,"respawnMs":300000},{"id":174,"kind":5,"rank":2,"respawnMs":300000},{"id":175,"kind":10,"rank":2,"respawnMs":300000},{"id":176,"kind":3,"rank":2,"respawnMs":300000},{"id":177,"kind":8,"rank":2,"respawnMs":300000},{"id":178,"kind":1,"rank":2,"respawnMs":300000},{"id":179,"kind":6,"rank":2,"respawnMs":300000}]},{"id":16,"chapter":2,"beat":6,"seed":23476,"hp":53,"damage":8.15,"speed":47.25,"units":[{"id":180,"kind":6,"rank":2,"respawnMs":300000},{"id":181,"kind":11,"rank":2,"respawnMs":300000},{"id":182,"kind":4,"rank":2,"respawnMs":300000},{"id":183,"kind":9,"rank":2,"respawnMs":300000},{"id":184,"kind":2,"rank":2,"respawnMs":300000},{"id":185,"kind":7,"rank":2,"respawnMs":300000},{"id":186,"kind":0,"rank":2,"respawnMs":300000},{"id":187,"kind":5,"rank":2,"respawnMs":300000},{"id":188,"kind":10,"rank":2,"respawnMs":300000},{"id":189,"kind":3,"rank":2,"respawnMs":300000},{"id":190,"kind":8,"rank":2,"respawnMs":300000},{"id":191,"kind":1,"rank":2,"respawnMs":300000}]},{"id":17,"chapter":2,"beat":7,"seed":31395,"hp":54,"damage":8.36,"speed":47.6,"units":[{"id":192,"kind":1,"rank":2,"respawnMs":300000},{"id":193,"kind":6,"rank":2,"respawnMs":300000},{"id":194,"kind":11,"rank":2,"respawnMs":300000},{"id":195,"kind":4,"rank":2,"respawnMs":300000},{"id":196,"kind":9,"rank":2,"respawnMs":300000},{"id":197,"kind":2,"rank":2,"respawnMs":300000},{"id":198,"kind":7,"rank":2,"respawnMs":300000},{"id":199,"kind":0,"rank":2,"respawnMs":300000},{"id":200,"kind":5,"rank":2,"respawnMs":300000},{"id":201,"kind":10,"rank":2,"respawnMs":300000},{"id":202,"kind":3,"rank":2,"respawnMs":300000},{"id":203,"kind":8,"rank":2,"respawnMs":300000}]},{"id":18,"chapter":2,"beat":8,"seed":39314,"hp":56,"damage":8.57,"speed":47.95,"units":[{"id":204,"kind":8,"rank":2,"respawnMs":300000},{"id":205,"kind":1,"rank":2,"respawnMs":300000},{"id":206,"kind":6,"rank":2,"respawnMs":300000},{"id":207,"kind":11,"rank":2,"respawnMs":300000},{"id":208,"kind":4,"rank":2,"respawnMs":300000},{"id":209,"kind":9,"rank":2,"respawnMs":300000},{"id":210,"kind":2,"rank":2,"respawnMs":300000},{"id":211,"kind":7,"rank":2,"respawnMs":300000},{"id":212,"kind":0,"rank":2,"respawnMs":300000},{"id":213,"kind":5,"rank":2,"respawnMs":300000},{"id":214,"kind":10,"rank":2,"respawnMs":300000},{"id":215,"kind":3,"rank":2,"respawnMs":300000}]},{"id":19,"chapter":2,"beat":9,"seed":47233,"hp":58,"damage":8.78,"speed":48.3,"units":[{"id":216,"kind":3,"rank":2,"respawnMs":300000},{"id":217,"kind":8,"rank":2,"respawnMs":300000},{"id":218,"kind":1,"rank":2,"respawnMs":300000},{"id":219,"kind":6,"rank":2,"respawnMs":300000},{"id":220,"kind":11,"rank":2,"respawnMs":300000},{"id":221,"kind":4,"rank":2,"respawnMs":300000},{"id":222,"kind":9,"rank":2,"respawnMs":300000},{"id":223,"kind":2,"rank":2,"respawnMs":300000},{"id":224,"kind":7,"rank":2,"respawnMs":300000},{"id":225,"kind":0,"rank":2,"respawnMs":300000},{"id":226,"kind":5,"rank":2,"respawnMs":300000},{"id":227,"kind":10,"rank":2,"respawnMs":300000}]},{"id":20,"chapter":2,"beat":10,"seed":55152,"hp":60,"damage":8.99,"speed":48.65,"units":[{"id":228,"kind":10,"rank":2,"respawnMs":300000},{"id":229,"kind":3,"rank":2,"respawnMs":300000},{"id":230,"kind":8,"rank":2,"respawnMs":300000},{"id":231,"kind":1,"rank":2,"respawnMs":300000},{"id":232,"kind":6,"rank":2,"respawnMs":300000},{"id":233,"kind":11,"rank":2,"respawnMs":300000},{"id":234,"kind":4,"rank":2,"respawnMs":300000},{"id":235,"kind":9,"rank":2,"respawnMs":300000},{"id":236,"kind":2,"rank":2,"respawnMs":300000},{"id":237,"kind":7,"rank":2,"respawnMs":300000},{"id":238,"kind":0,"rank":2,"respawnMs":300000},{"id":239,"kind":5,"rank":2,"respawnMs":300000}],"boss":{"id":2,"hp":484,"damage":18,"phases":2,"respawn":false,"endsChapter":true}},{"id":21,"chapter":3,"beat":1,"seed":63071,"hp":62,"damage":9.2,"speed":49.0,"units":[{"id":240,"kind":6,"rank":3,"respawnMs":300000},{"id":241,"kind":11,"rank":3,"respawnMs":300000},{"id":242,"kind":4,"rank":3,"respawnMs":300000},{"id":243,"kind":9,"rank":3,"respawnMs":300000},{"id":244,"kind":2,"rank":3,"respawnMs":300000},{"id":245,"kind":7,"rank":3,"respawnMs":300000},{"id":246,"kind":0,"rank":3,"respawnMs":300000},{"id":247,"kind":5,"rank":3,"respawnMs":300000},{"id":248,"kind":10,"rank":3,"respawnMs":300000},{"id":249,"kind":3,"rank":3,"respawnMs":300000},{"id":250,"kind":8,"rank":3,"respawnMs":300000},{"id":251,"kind":1,"rank":3,"respawnMs":300000}]},{"id":22,"chapter":3,"beat":2,"seed":70990,"hp":63,"damage":9.41,"speed":49.35,"units":[{"id":252,"kind":1,"rank":3,"respawnMs":300000},{"id":253,"kind":6,"rank":3,"respawnMs":300000},{"id":254,"kind":11,"rank":3,"respawnMs":300000},{"id":255,"kind":4,"rank":3,"respawnMs":300000},{"id":256,"kind":9,"rank":3,"respawnMs":300000},{"id":257,"kind":2,"rank":3,"respawnMs":300000},{"id":258,"kind":7,"rank":3,"respawnMs":300000},{"id":259,"kind":0,"rank":3,"respawnMs":300000},{"id":260,"kind":5,"rank":3,"respawnMs":300000},{"id":261,"kind":10,"rank":3,"respawnMs":300000},{"id":262,"kind":3,"rank":3,"respawnMs":300000},{"id":263,"kind":8,"rank":3,"respawnMs":300000}]},{"id":23,"chapter":3,"beat":3,"seed":78909,"hp":65,"damage":9.62,"speed":49.7,"units":[{"id":264,"kind":8,"rank":3,"respawnMs":300000},{"id":265,"kind":1,"rank":3,"respawnMs":300000},{"id":266,"kind":6,"rank":3,"respawnMs":300000},{"id":267,"kind":11,"rank":3,"respawnMs":300000},{"id":268,"kind":4,"rank":3,"respawnMs":300000},{"id":269,"kind":9,"rank":3,"respawnMs":300000},{"id":270,"kind":2,"rank":3,"respawnMs":300000},{"id":271,"kind":7,"rank":3,"respawnMs":300000},{"id":272,"kind":0,"rank":3,"respawnMs":300000},{"id":273,"kind":5,"rank":3,"respawnMs":300000},{"id":274,"kind":10,"rank":3,"respawnMs":300000},{"id":275,"kind":3,"rank":3,"respawnMs":300000}]},{"id":24,"chapter":3,"beat":4,"seed":86828,"hp":67,"damage":9.83,"speed":50.05,"units":[{"id":276,"kind":3,"rank":3,"respawnMs":300000},{"id":277,"kind":8,"rank":3,"respawnMs":300000},{"id":278,"kind":1,"rank":3,"respawnMs":300000},{"id":279,"kind":6,"rank":3,"respawnMs":300000},{"id":280,"kind":11,"rank":3,"respawnMs":300000},{"id":281,"kind":4,"rank":3,"respawnMs":300000},{"id":282,"kind":9,"rank":3,"respawnMs":300000},{"id":283,"kind":2,"rank":3,"respawnMs":300000},{"id":284,"kind":7,"rank":3,"respawnMs":300000},{"id":285,"kind":0,"rank":3,"respawnMs":300000},{"id":286,"kind":5,"rank":3,"respawnMs":300000},{"id":287,"kind":10,"rank":3,"respawnMs":300000}]},{"id":25,"chapter":3,"beat":5,"seed":94747,"hp":69,"damage":10.04,"speed":50.4,"units":[{"id":288,"kind":10,"rank":3,"respawnMs":300000},{"id":289,"kind":3,"rank":3,"respawnMs":300000},{"id":290,"kind":8,"rank":3,"respawnMs":300000},{"id":291,"kind":1,"rank":3,"respawnMs":300000},{"id":292,"kind":6,"rank":3,"respawnMs":300000},{"id":293,"kind":11,"rank":3,"respawnMs":300000},{"id":294,"kind":4,"rank":3,"respawnMs":300000},{"id":295,"kind":9,"rank":3,"respawnMs":300000},{"id":296,"kind":2,"rank":3,"respawnMs":300000},{"id":297,"kind":7,"rank":3,"respawnMs":300000},{"id":298,"kind":0,"rank":3,"respawnMs":300000},{"id":299,"kind":5,"rank":3,"respawnMs":300000}]},{"id":26,"chapter":3,"beat":6,"seed":102666,"hp":71,"damage":10.25,"speed":50.75,"units":[{"id":300,"kind":5,"rank":3,"respawnMs":300000},{"id":301,"kind":10,"rank":3,"respawnMs":300000},{"id":302,"kind":3,"rank":3,"respawnMs":300000},{"id":303,"kind":8,"rank":3,"respawnMs":300000},{"id":304,"kind":1,"rank":3,"respawnMs":300000},{"id":305,"kind":6,"rank":3,"respawnMs":300000},{"id":306,"kind":11,"rank":3,"respawnMs":300000},{"id":307,"kind":4,"rank":3,"respawnMs":300000},{"id":308,"kind":9,"rank":3,"respawnMs":300000},{"id":309,"kind":2,"rank":3,"respawnMs":300000},{"id":310,"kind":7,"rank":3,"respawnMs":300000},{"id":311,"kind":0,"rank":3,"respawnMs":300000}]},{"id":27,"chapter":3,"beat":7,"seed":5856,"hp":72,"damage":10.46,"speed":51.1,"units":[{"id":312,"kind":0,"rank":3,"respawnMs":300000},{"id":313,"kind":5,"rank":3,"respawnMs":300000},{"id":314,"kind":10,"rank":3,"respawnMs":300000},{"id":315,"kind":3,"rank":3,"respawnMs":300000},{"id":316,"kind":8,"rank":3,"respawnMs":300000},{"id":317,"kind":1,"rank":3,"respawnMs":300000},{"id":318,"kind":6,"rank":3,"respawnMs":300000},{"id":319,"kind":11,"rank":3,"respawnMs":300000},{"id":320,"kind":4,"rank":3,"respawnMs":300000},{"id":321,"kind":9,"rank":3,"respawnMs":300000},{"id":322,"kind":2,"rank":3,"respawnMs":300000},{"id":323,"kind":7,"rank":3,"respawnMs":300000}]},{"id":28,"chapter":3,"beat":8,"seed":13775,"hp":74,"damage":10.67,"speed":51.45,"units":[{"id":324,"kind":7,"rank":3,"respawnMs":300000},{"id":325,"kind":0,"rank":3,"respawnMs":300000},{"id":326,"kind":5,"rank":3,"respawnMs":300000},{"id":327,"kind":10,"rank":3,"respawnMs":300000},{"id":328,"kind":3,"rank":3,"respawnMs":300000},{"id":329,"kind":8,"rank":3,"respawnMs":300000},{"id":330,"kind":1,"rank":3,"respawnMs":300000},{"id":331,"kind":6,"rank":3,"respawnMs":300000},{"id":332,"kind":11,"rank":3,"respawnMs":300000},{"id":333,"kind":4,"rank":3,"respawnMs":300000},{"id":334,"kind":9,"rank":3,"respawnMs":300000},{"id":335,"kind":2,"rank":3,"respawnMs":300000}]},{"id":29,"chapter":3,"beat":9,"seed":21694,"hp":76,"damage":10.88,"speed":51.8,"units":[{"id":336,"kind":2,"rank":3,"respawnMs":300000},{"id":337,"kind":7,"rank":3,"respawnMs":300000},{"id":338,"kind":0,"rank":3,"respawnMs":300000},{"id":339,"kind":5,"rank":3,"respawnMs":300000},{"id":340,"kind":10,"rank":3,"respawnMs":300000},{"id":341,"kind":3,"rank":3,"respawnMs":300000},{"id":342,"kind":8,"rank":3,"respawnMs":300000},{"id":343,"kind":1,"rank":3,"respawnMs":300000},{"id":344,"kind":6,"rank":3,"respawnMs":300000},{"id":345,"kind":11,"rank":3,"respawnMs":300000},{"id":346,"kind":4,"rank":3,"respawnMs":300000},{"id":347,"kind":9,"rank":3,"respawnMs":300000}]},{"id":30,"chapter":3,"beat":10,"seed":29613,"hp":78,"damage":11.09,"speed":52.15,"units":[{"id":348,"kind":9,"rank":3,"respawnMs":300000},{"id":349,"kind":2,"rank":3,"respawnMs":300000},{"id":350,"kind":7,"rank":3,"respawnMs":300000},{"id":351,"kind":0,"rank":3,"respawnMs":300000},{"id":352,"kind":5,"rank":3,"respawnMs":300000},{"id":353,"kind":10,"rank":3,"respawnMs":300000},{"id":354,"kind":3,"rank":3,"respawnMs":300000},{"id":355,"kind":8,"rank":3,"respawnMs":300000},{"id":356,"kind":1,"rank":3,"respawnMs":300000},{"id":357,"kind":6,"rank":3,"respawnMs":300000},{"id":358,"kind":11,"rank":3,"respawnMs":300000},{"id":359,"kind":4,"rank":3,"respawnMs":300000}],"boss":{"id":3,"hp":716,"damage":21,"phases":2,"respawn":false,"endsChapter":true}},{"id":31,"chapter":4,"beat":1,"seed":37532,"hp":80,"damage":11.3,"speed":52.5,"units":[{"id":360,"kind":5,"rank":4,"respawnMs":300000},{"id":361,"kind":10,"rank":4,"respawnMs":300000},{"id":362,"kind":3,"rank":4,"respawnMs":300000},{"id":363,"kind":8,"rank":4,"respawnMs":300000},{"id":364,"kind":1,"rank":4,"respawnMs":300000},{"id":365,"kind":6,"rank":4,"respawnMs":300000},{"id":366,"kind":11,"rank":4,"respawnMs":300000},{"id":367,"kind":4,"rank":4,"respawnMs":300000},{"id":368,"kind":9,"rank":4,"respawnMs":300000},{"id":369,"kind":2,"rank":4,"respawnMs":300000},{"id":370,"kind":7,"rank":4,"respawnMs":300000},{"id":371,"kind":0,"rank":4,"respawnMs":300000}]},{"id":32,"chapter":4,"beat":2,"seed":45451,"hp":81,"damage":11.51,"speed":52.85,"units":[{"id":372,"kind":0,"rank":4,"respawnMs":300000},{"id":373,"kind":5,"rank":4,"respawnMs":300000},{"id":374,"kind":10,"rank":4,"respawnMs":300000},{"id":375,"kind":3,"rank":4,"respawnMs":300000},{"id":376,"kind":8,"rank":4,"respawnMs":300000},{"id":377,"kind":1,"rank":4,"respawnMs":300000},{"id":378,"kind":6,"rank":4,"respawnMs":300000},{"id":379,"kind":11,"rank":4,"respawnMs":300000},{"id":380,"kind":4,"rank":4,"respawnMs":300000},{"id":381,"kind":9,"rank":4,"respawnMs":300000},{"id":382,"kind":2,"rank":4,"respawnMs":300000},{"id":383,"kind":7,"rank":4,"respawnMs":300000}]},{"id":33,"chapter":4,"beat":3,"seed":53370,"hp":83,"damage":11.72,"speed":53.2,"units":[{"id":384,"kind":7,"rank":4,"respawnMs":300000},{"id":385,"kind":0,"rank":4,"respawnMs":300000},{"id":386,"kind":5,"rank":4,"respawnMs":300000},{"id":387,"kind":10,"rank":4,"respawnMs":300000},{"id":388,"kind":3,"rank":4,"respawnMs":300000},{"id":389,"kind":8,"rank":4,"respawnMs":300000},{"id":390,"kind":1,"rank":4,"respawnMs":300000},{"id":391,"kind":6,"rank":4,"respawnMs":300000},{"id":392,"kind":11,"rank":4,"respawnMs":300000},{"id":393,"kind":4,"rank":4,"respawnMs":300000},{"id":394,"kind":9,"rank":4,"respawnMs":300000},{"id":395,"kind":2,"rank":4,"respawnMs":300000}]},{"id":34,"chapter":4,"beat":4,"seed":61289,"hp":85,"damage":11.93,"speed":53.55,"units":[{"id":396,"kind":2,"rank":4,"respawnMs":300000},{"id":397,"kind":7,"rank":4,"respawnMs":300000},{"id":398,"kind":0,"rank":4,"respawnMs":300000},{"id":399,"kind":5,"rank":4,"respawnMs":300000},{"id":400,"kind":10,"rank":4,"respawnMs":300000},{"id":401,"kind":3,"rank":4,"respawnMs":300000},{"id":402,"kind":8,"rank":4,"respawnMs":300000},{"id":403,"kind":1,"rank":4,"respawnMs":300000},{"id":404,"kind":6,"rank":4,"respawnMs":300000},{"id":405,"kind":11,"rank":4,"respawnMs":300000},{"id":406,"kind":4,"rank":4,"respawnMs":300000},{"id":407,"kind":9,"rank":4,"respawnMs":300000}]},{"id":35,"chapter":4,"beat":5,"seed":69208,"hp":87,"damage":12.14,"speed":53.9,"units":[{"id":408,"kind":9,"rank":4,"respawnMs":300000},{"id":409,"kind":2,"rank":4,"respawnMs":300000},{"id":410,"kind":7,"rank":4,"respawnMs":300000},{"id":411,"kind":0,"rank":4,"respawnMs":300000},{"id":412,"kind":5,"rank":4,"respawnMs":300000},{"id":413,"kind":10,"rank":4,"respawnMs":300000},{"id":414,"kind":3,"rank":4,"respawnMs":300000},{"id":415,"kind":8,"rank":4,"respawnMs":300000},{"id":416,"kind":1,"rank":4,"respawnMs":300000},{"id":417,"kind":6,"rank":4,"respawnMs":300000},{"id":418,"kind":11,"rank":4,"respawnMs":300000},{"id":419,"kind":4,"rank":4,"respawnMs":300000}]},{"id":36,"chapter":4,"beat":6,"seed":77127,"hp":89,"damage":12.35,"speed":54.25,"units":[{"id":420,"kind":4,"rank":4,"respawnMs":300000},{"id":421,"kind":9,"rank":4,"respawnMs":300000},{"id":422,"kind":2,"rank":4,"respawnMs":300000},{"id":423,"kind":7,"rank":4,"respawnMs":300000},{"id":424,"kind":0,"rank":4,"respawnMs":300000},{"id":425,"kind":5,"rank":4,"respawnMs":300000},{"id":426,"kind":10,"rank":4,"respawnMs":300000},{"id":427,"kind":3,"rank":4,"respawnMs":300000},{"id":428,"kind":8,"rank":4,"respawnMs":300000},{"id":429,"kind":1,"rank":4,"respawnMs":300000},{"id":430,"kind":6,"rank":4,"respawnMs":300000},{"id":431,"kind":11,"rank":4,"respawnMs":300000}]},{"id":37,"chapter":4,"beat":7,"seed":85046,"hp":90,"damage":12.56,"speed":54.6,"units":[{"id":432,"kind":11,"rank":4,"respawnMs":300000},{"id":433,"kind":4,"rank":4,"respawnMs":300000},{"id":434,"kind":9,"rank":4,"respawnMs":300000},{"id":435,"kind":2,"rank":4,"respawnMs":300000},{"id":436,"kind":7,"rank":4,"respawnMs":300000},{"id":437,"kind":0,"rank":4,"respawnMs":300000},{"id":438,"kind":5,"rank":4,"respawnMs":300000},{"id":439,"kind":10,"rank":4,"respawnMs":300000},{"id":440,"kind":3,"rank":4,"respawnMs":300000},{"id":441,"kind":8,"rank":4,"respawnMs":300000},{"id":442,"kind":1,"rank":4,"respawnMs":300000},{"id":443,"kind":6,"rank":4,"respawnMs":300000}]},{"id":38,"chapter":4,"beat":8,"seed":92965,"hp":92,"damage":12.77,"speed":54.95,"units":[{"id":444,"kind":6,"rank":4,"respawnMs":300000},{"id":445,"kind":11,"rank":4,"respawnMs":300000},{"id":446,"kind":4,"rank":4,"respawnMs":300000},{"id":447,"kind":9,"rank":4,"respawnMs":300000},{"id":448,"kind":2,"rank":4,"respawnMs":300000},{"id":449,"kind":7,"rank":4,"respawnMs":300000},{"id":450,"kind":0,"rank":4,"respawnMs":300000},{"id":451,"kind":5,"rank":4,"respawnMs":300000},{"id":452,"kind":10,"rank":4,"respawnMs":300000},{"id":453,"kind":3,"rank":4,"respawnMs":300000},{"id":454,"kind":8,"rank":4,"respawnMs":300000},{"id":455,"kind":1,"rank":4,"respawnMs":300000}]},{"id":39,"chapter":4,"beat":9,"seed":100884,"hp":94,"damage":12.98,"speed":55.3,"units":[{"id":456,"kind":1,"rank":4,"respawnMs":300000},{"id":457,"kind":6,"rank":4,"respawnMs":300000},{"id":458,"kind":11,"rank":4,"respawnMs":300000},{"id":459,"kind":4,"rank":4,"respawnMs":300000},{"id":460,"kind":9,"rank":4,"respawnMs":300000},{"id":461,"kind":2,"rank":4,"respawnMs":300000},{"id":462,"kind":7,"rank":4,"respawnMs":300000},{"id":463,"kind":0,"rank":4,"respawnMs":300000},{"id":464,"kind":5,"rank":4,"respawnMs":300000},{"id":465,"kind":10,"rank":4,"respawnMs":300000},{"id":466,"kind":3,"rank":4,"respawnMs":300000},{"id":467,"kind":8,"rank":4,"respawnMs":300000}]},{"id":40,"chapter":4,"beat":10,"seed":4074,"hp":96,"damage":13.19,"speed":55.65,"units":[{"id":468,"kind":8,"rank":4,"respawnMs":300000},{"id":469,"kind":1,"rank":4,"respawnMs":300000},{"id":470,"kind":6,"rank":4,"respawnMs":300000},{"id":471,"kind":11,"rank":4,"respawnMs":300000},{"id":472,"kind":4,"rank":4,"respawnMs":300000},{"id":473,"kind":9,"rank":4,"respawnMs":300000},{"id":474,"kind":2,"rank":4,"respawnMs":300000},{"id":475,"kind":7,"rank":4,"respawnMs":300000},{"id":476,"kind":0,"rank":4,"respawnMs":300000},{"id":477,"kind":5,"rank":4,"respawnMs":300000},{"id":478,"kind":10,"rank":4,"respawnMs":300000},{"id":479,"kind":3,"rank":4,"respawnMs":300000}],"boss":{"id":4,"hp":976,"damage":24,"phases":2,"respawn":false,"endsChapter":true}},{"id":41,"chapter":5,"beat":1,"seed":11993,"hp":98,"damage":13.4,"speed":56.0,"units":[{"id":480,"kind":4,"rank":5,"respawnMs":300000},{"id":481,"kind":9,"rank":5,"respawnMs":300000},{"id":482,"kind":2,"rank":5,"respawnMs":300000},{"id":483,"kind":7,"rank":5,"respawnMs":300000},{"id":484,"kind":0,"rank":5,"respawnMs":300000},{"id":485,"kind":5,"rank":5,"respawnMs":300000},{"id":486,"kind":10,"rank":5,"respawnMs":300000},{"id":487,"kind":3,"rank":5,"respawnMs":300000},{"id":488,"kind":8,"rank":5,"respawnMs":300000},{"id":489,"kind":1,"rank":5,"respawnMs":300000},{"id":490,"kind":6,"rank":5,"respawnMs":300000},{"id":491,"kind":11,"rank":5,"respawnMs":300000}]},{"id":42,"chapter":5,"beat":2,"seed":19912,"hp":99,"damage":13.61,"speed":56.35,"units":[{"id":492,"kind":11,"rank":5,"respawnMs":300000},{"id":493,"kind":4,"rank":5,"respawnMs":300000},{"id":494,"kind":9,"rank":5,"respawnMs":300000},{"id":495,"kind":2,"rank":5,"respawnMs":300000},{"id":496,"kind":7,"rank":5,"respawnMs":300000},{"id":497,"kind":0,"rank":5,"respawnMs":300000},{"id":498,"kind":5,"rank":5,"respawnMs":300000},{"id":499,"kind":10,"rank":5,"respawnMs":300000},{"id":500,"kind":3,"rank":5,"respawnMs":300000},{"id":501,"kind":8,"rank":5,"respawnMs":300000},{"id":502,"kind":1,"rank":5,"respawnMs":300000},{"id":503,"kind":6,"rank":5,"respawnMs":300000}]},{"id":43,"chapter":5,"beat":3,"seed":27831,"hp":101,"damage":13.82,"speed":56.7,"units":[{"id":504,"kind":6,"rank":5,"respawnMs":300000},{"id":505,"kind":11,"rank":5,"respawnMs":300000},{"id":506,"kind":4,"rank":5,"respawnMs":300000},{"id":507,"kind":9,"rank":5,"respawnMs":300000},{"id":508,"kind":2,"rank":5,"respawnMs":300000},{"id":509,"kind":7,"rank":5,"respawnMs":300000},{"id":510,"kind":0,"rank":5,"respawnMs":300000},{"id":511,"kind":5,"rank":5,"respawnMs":300000},{"id":512,"kind":10,"rank":5,"respawnMs":300000},{"id":513,"kind":3,"rank":5,"respawnMs":300000},{"id":514,"kind":8,"rank":5,"respawnMs":300000},{"id":515,"kind":1,"rank":5,"respawnMs":300000}]},{"id":44,"chapter":5,"beat":4,"seed":35750,"hp":103,"damage":14.03,"speed":57.05,"units":[{"id":516,"kind":1,"rank":5,"respawnMs":300000},{"id":517,"kind":6,"rank":5,"respawnMs":300000},{"id":518,"kind":11,"rank":5,"respawnMs":300000},{"id":519,"kind":4,"rank":5,"respawnMs":300000},{"id":520,"kind":9,"rank":5,"respawnMs":300000},{"id":521,"kind":2,"rank":5,"respawnMs":300000},{"id":522,"kind":7,"rank":5,"respawnMs":300000},{"id":523,"kind":0,"rank":5,"respawnMs":300000},{"id":524,"kind":5,"rank":5,"respawnMs":300000},{"id":525,"kind":10,"rank":5,"respawnMs":300000},{"id":526,"kind":3,"rank":5,"respawnMs":300000},{"id":527,"kind":8,"rank":5,"respawnMs":300000}]},{"id":45,"chapter":5,"beat":5,"seed":43669,"hp":105,"damage":14.24,"speed":57.4,"units":[{"id":528,"kind":8,"rank":5,"respawnMs":300000},{"id":529,"kind":1,"rank":5,"respawnMs":300000},{"id":530,"kind":6,"rank":5,"respawnMs":300000},{"id":531,"kind":11,"rank":5,"respawnMs":300000},{"id":532,"kind":4,"rank":5,"respawnMs":300000},{"id":533,"kind":9,"rank":5,"respawnMs":300000},{"id":534,"kind":2,"rank":5,"respawnMs":300000},{"id":535,"kind":7,"rank":5,"respawnMs":300000},{"id":536,"kind":0,"rank":5,"respawnMs":300000},{"id":537,"kind":5,"rank":5,"respawnMs":300000},{"id":538,"kind":10,"rank":5,"respawnMs":300000},{"id":539,"kind":3,"rank":5,"respawnMs":300000}]},{"id":46,"chapter":5,"beat":6,"seed":51588,"hp":107,"damage":14.45,"speed":57.75,"units":[{"id":540,"kind":3,"rank":5,"respawnMs":300000},{"id":541,"kind":8,"rank":5,"respawnMs":300000},{"id":542,"kind":1,"rank":5,"respawnMs":300000},{"id":543,"kind":6,"rank":5,"respawnMs":300000},{"id":544,"kind":11,"rank":5,"respawnMs":300000},{"id":545,"kind":4,"rank":5,"respawnMs":300000},{"id":546,"kind":9,"rank":5,"respawnMs":300000},{"id":547,"kind":2,"rank":5,"respawnMs":300000},{"id":548,"kind":7,"rank":5,"respawnMs":300000},{"id":549,"kind":0,"rank":5,"respawnMs":300000},{"id":550,"kind":5,"rank":5,"respawnMs":300000},{"id":551,"kind":10,"rank":5,"respawnMs":300000}]},{"id":47,"chapter":5,"beat":7,"seed":59507,"hp":108,"damage":14.66,"speed":58.099999999999994,"units":[{"id":552,"kind":10,"rank":5,"respawnMs":300000},{"id":553,"kind":3,"rank":5,"respawnMs":300000},{"id":554,"kind":8,"rank":5,"respawnMs":300000},{"id":555,"kind":1,"rank":5,"respawnMs":300000},{"id":556,"kind":6,"rank":5,"respawnMs":300000},{"id":557,"kind":11,"rank":5,"respawnMs":300000},{"id":558,"kind":4,"rank":5,"respawnMs":300000},{"id":559,"kind":9,"rank":5,"respawnMs":300000},{"id":560,"kind":2,"rank":5,"respawnMs":300000},{"id":561,"kind":7,"rank":5,"respawnMs":300000},{"id":562,"kind":0,"rank":5,"respawnMs":300000},{"id":563,"kind":5,"rank":5,"respawnMs":300000}]},{"id":48,"chapter":5,"beat":8,"seed":67426,"hp":110,"damage":14.87,"speed":58.45,"units":[{"id":564,"kind":5,"rank":5,"respawnMs":300000},{"id":565,"kind":10,"rank":5,"respawnMs":300000},{"id":566,"kind":3,"rank":5,"respawnMs":300000},{"id":567,"kind":8,"rank":5,"respawnMs":300000},{"id":568,"kind":1,"rank":5,"respawnMs":300000},{"id":569,"kind":6,"rank":5,"respawnMs":300000},{"id":570,"kind":11,"rank":5,"respawnMs":300000},{"id":571,"kind":4,"rank":5,"respawnMs":300000},{"id":572,"kind":9,"rank":5,"respawnMs":300000},{"id":573,"kind":2,"rank":5,"respawnMs":300000},{"id":574,"kind":7,"rank":5,"respawnMs":300000},{"id":575,"kind":0,"rank":5,"respawnMs":300000}]},{"id":49,"chapter":5,"beat":9,"seed":75345,"hp":112,"damage":15.08,"speed":58.8,"units":[{"id":576,"kind":0,"rank":5,"respawnMs":300000},{"id":577,"kind":5,"rank":5,"respawnMs":300000},{"id":578,"kind":10,"rank":5,"respawnMs":300000},{"id":579,"kind":3,"rank":5,"respawnMs":300000},{"id":580,"kind":8,"rank":5,"respawnMs":300000},{"id":581,"kind":1,"rank":5,"respawnMs":300000},{"id":582,"kind":6,"rank":5,"respawnMs":300000},{"id":583,"kind":11,"rank":5,"respawnMs":300000},{"id":584,"kind":4,"rank":5,"respawnMs":300000},{"id":585,"kind":9,"rank":5,"respawnMs":300000},{"id":586,"kind":2,"rank":5,"respawnMs":300000},{"id":587,"kind":7,"rank":5,"respawnMs":300000}]},{"id":50,"chapter":5,"beat":10,"seed":83264,"hp":114,"damage":15.29,"speed":59.15,"units":[{"id":588,"kind":7,"rank":5,"respawnMs":300000},{"id":589,"kind":0,"rank":5,"respawnMs":300000},{"id":590,"kind":5,"rank":5,"respawnMs":300000},{"id":591,"kind":10,"rank":5,"respawnMs":300000},{"id":592,"kind":3,"rank":5,"respawnMs":300000},{"id":593,"kind":8,"rank":5,"respawnMs":300000},{"id":594,"kind":1,"rank":5,"respawnMs":300000},{"id":595,"kind":6,"rank":5,"respawnMs":300000},{"id":596,"kind":11,"rank":5,"respawnMs":300000},{"id":597,"kind":4,"rank":5,"respawnMs":300000},{"id":598,"kind":9,"rank":5,"respawnMs":300000},{"id":599,"kind":2,"rank":5,"respawnMs":300000}],"boss":{"id":5,"hp":1264,"damage":27,"phases":2,"respawn":false,"endsChapter":true}},{"id":51,"chapter":6,"beat":1,"seed":91183,"hp":116,"damage":15.5,"speed":59.5,"units":[{"id":600,"kind":3,"rank":6,"respawnMs":300000},{"id":601,"kind":8,"rank":6,"respawnMs":300000},{"id":602,"kind":1,"rank":6,"respawnMs":300000},{"id":603,"kind":6,"rank":6,"respawnMs":300000},{"id":604,"kind":11,"rank":6,"respawnMs":300000},{"id":605,"kind":4,"rank":6,"respawnMs":300000},{"id":606,"kind":9,"rank":6,"respawnMs":300000},{"id":607,"kind":2,"rank":6,"respawnMs":300000},{"id":608,"kind":7,"rank":6,"respawnMs":300000},{"id":609,"kind":0,"rank":6,"respawnMs":300000},{"id":610,"kind":5,"rank":6,"respawnMs":300000},{"id":611,"kind":10,"rank":6,"respawnMs":300000}]},{"id":52,"chapter":6,"beat":2,"seed":99102,"hp":117,"damage":15.71,"speed":59.849999999999994,"units":[{"id":612,"kind":10,"rank":6,"respawnMs":300000},{"id":613,"kind":3,"rank":6,"respawnMs":300000},{"id":614,"kind":8,"rank":6,"respawnMs":300000},{"id":615,"kind":1,"rank":6,"respawnMs":300000},{"id":616,"kind":6,"rank":6,"respawnMs":300000},{"id":617,"kind":11,"rank":6,"respawnMs":300000},{"id":618,"kind":4,"rank":6,"respawnMs":300000},{"id":619,"kind":9,"rank":6,"respawnMs":300000},{"id":620,"kind":2,"rank":6,"respawnMs":300000},{"id":621,"kind":7,"rank":6,"respawnMs":300000},{"id":622,"kind":0,"rank":6,"respawnMs":300000},{"id":623,"kind":5,"rank":6,"respawnMs":300000}]},{"id":53,"chapter":6,"beat":3,"seed":2292,"hp":119,"damage":15.92,"speed":60.2,"units":[{"id":624,"kind":5,"rank":6,"respawnMs":300000},{"id":625,"kind":10,"rank":6,"respawnMs":300000},{"id":626,"kind":3,"rank":6,"respawnMs":300000},{"id":627,"kind":8,"rank":6,"respawnMs":300000},{"id":628,"kind":1,"rank":6,"respawnMs":300000},{"id":629,"kind":6,"rank":6,"respawnMs":300000},{"id":630,"kind":11,"rank":6,"respawnMs":300000},{"id":631,"kind":4,"rank":6,"respawnMs":300000},{"id":632,"kind":9,"rank":6,"respawnMs":300000},{"id":633,"kind":2,"rank":6,"respawnMs":300000},{"id":634,"kind":7,"rank":6,"respawnMs":300000},{"id":635,"kind":0,"rank":6,"respawnMs":300000}]},{"id":54,"chapter":6,"beat":4,"seed":10211,"hp":121,"damage":16.13,"speed":60.55,"units":[{"id":636,"kind":0,"rank":6,"respawnMs":300000},{"id":637,"kind":5,"rank":6,"respawnMs":300000},{"id":638,"kind":10,"rank":6,"respawnMs":300000},{"id":639,"kind":3,"rank":6,"respawnMs":300000},{"id":640,"kind":8,"rank":6,"respawnMs":300000},{"id":641,"kind":1,"rank":6,"respawnMs":300000},{"id":642,"kind":6,"rank":6,"respawnMs":300000},{"id":643,"kind":11,"rank":6,"respawnMs":300000},{"id":644,"kind":4,"rank":6,"respawnMs":300000},{"id":645,"kind":9,"rank":6,"respawnMs":300000},{"id":646,"kind":2,"rank":6,"respawnMs":300000},{"id":647,"kind":7,"rank":6,"respawnMs":300000}]},{"id":55,"chapter":6,"beat":5,"seed":18130,"hp":123,"damage":16.34,"speed":60.9,"units":[{"id":648,"kind":7,"rank":6,"respawnMs":300000},{"id":649,"kind":0,"rank":6,"respawnMs":300000},{"id":650,"kind":5,"rank":6,"respawnMs":300000},{"id":651,"kind":10,"rank":6,"respawnMs":300000},{"id":652,"kind":3,"rank":6,"respawnMs":300000},{"id":653,"kind":8,"rank":6,"respawnMs":300000},{"id":654,"kind":1,"rank":6,"respawnMs":300000},{"id":655,"kind":6,"rank":6,"respawnMs":300000},{"id":656,"kind":11,"rank":6,"respawnMs":300000},{"id":657,"kind":4,"rank":6,"respawnMs":300000},{"id":658,"kind":9,"rank":6,"respawnMs":300000},{"id":659,"kind":2,"rank":6,"respawnMs":300000}]},{"id":56,"chapter":6,"beat":6,"seed":26049,"hp":125,"damage":16.55,"speed":61.25,"units":[{"id":660,"kind":2,"rank":6,"respawnMs":300000},{"id":661,"kind":7,"rank":6,"respawnMs":300000},{"id":662,"kind":0,"rank":6,"respawnMs":300000},{"id":663,"kind":5,"rank":6,"respawnMs":300000},{"id":664,"kind":10,"rank":6,"respawnMs":300000},{"id":665,"kind":3,"rank":6,"respawnMs":300000},{"id":666,"kind":8,"rank":6,"respawnMs":300000},{"id":667,"kind":1,"rank":6,"respawnMs":300000},{"id":668,"kind":6,"rank":6,"respawnMs":300000},{"id":669,"kind":11,"rank":6,"respawnMs":300000},{"id":670,"kind":4,"rank":6,"respawnMs":300000},{"id":671,"kind":9,"rank":6,"respawnMs":300000}]},{"id":57,"chapter":6,"beat":7,"seed":33968,"hp":126,"damage":16.76,"speed":61.599999999999994,"units":[{"id":672,"kind":9,"rank":6,"respawnMs":300000},{"id":673,"kind":2,"rank":6,"respawnMs":300000},{"id":674,"kind":7,"rank":6,"respawnMs":300000},{"id":675,"kind":0,"rank":6,"respawnMs":300000},{"id":676,"kind":5,"rank":6,"respawnMs":300000},{"id":677,"kind":10,"rank":6,"respawnMs":300000},{"id":678,"kind":3,"rank":6,"respawnMs":300000},{"id":679,"kind":8,"rank":6,"respawnMs":300000},{"id":680,"kind":1,"rank":6,"respawnMs":300000},{"id":681,"kind":6,"rank":6,"respawnMs":300000},{"id":682,"kind":11,"rank":6,"respawnMs":300000},{"id":683,"kind":4,"rank":6,"respawnMs":300000}]},{"id":58,"chapter":6,"beat":8,"seed":41887,"hp":128,"damage":16.97,"speed":61.95,"units":[{"id":684,"kind":4,"rank":6,"respawnMs":300000},{"id":685,"kind":9,"rank":6,"respawnMs":300000},{"id":686,"kind":2,"rank":6,"respawnMs":300000},{"id":687,"kind":7,"rank":6,"respawnMs":300000},{"id":688,"kind":0,"rank":6,"respawnMs":300000},{"id":689,"kind":5,"rank":6,"respawnMs":300000},{"id":690,"kind":10,"rank":6,"respawnMs":300000},{"id":691,"kind":3,"rank":6,"respawnMs":300000},{"id":692,"kind":8,"rank":6,"respawnMs":300000},{"id":693,"kind":1,"rank":6,"respawnMs":300000},{"id":694,"kind":6,"rank":6,"respawnMs":300000},{"id":695,"kind":11,"rank":6,"respawnMs":300000}]},{"id":59,"chapter":6,"beat":9,"seed":49806,"hp":130,"damage":17.18,"speed":62.3,"units":[{"id":696,"kind":11,"rank":6,"respawnMs":300000},{"id":697,"kind":4,"rank":6,"respawnMs":300000},{"id":698,"kind":9,"rank":6,"respawnMs":300000},{"id":699,"kind":2,"rank":6,"respawnMs":300000},{"id":700,"kind":7,"rank":6,"respawnMs":300000},{"id":701,"kind":0,"rank":6,"respawnMs":300000},{"id":702,"kind":5,"rank":6,"respawnMs":300000},{"id":703,"kind":10,"rank":6,"respawnMs":300000},{"id":704,"kind":3,"rank":6,"respawnMs":300000},{"id":705,"kind":8,"rank":6,"respawnMs":300000},{"id":706,"kind":1,"rank":6,"respawnMs":300000},{"id":707,"kind":6,"rank":6,"respawnMs":300000}]},{"id":60,"chapter":6,"beat":10,"seed":57725,"hp":132,"damage":17.39,"speed":62.65,"units":[{"id":708,"kind":6,"rank":6,"respawnMs":300000},{"id":709,"kind":11,"rank":6,"respawnMs":300000},{"id":710,"kind":4,"rank":6,"respawnMs":300000},{"id":711,"kind":9,"rank":6,"respawnMs":300000},{"id":712,"kind":2,"rank":6,"respawnMs":300000},{"id":713,"kind":7,"rank":6,"respawnMs":300000},{"id":714,"kind":0,"rank":6,"respawnMs":300000},{"id":715,"kind":5,"rank":6,"respawnMs":300000},{"id":716,"kind":10,"rank":6,"respawnMs":300000},{"id":717,"kind":3,"rank":6,"respawnMs":300000},{"id":718,"kind":8,"rank":6,"respawnMs":300000},{"id":719,"kind":1,"rank":6,"respawnMs":300000}],"boss":{"id":6,"hp":1580,"damage":30,"phases":3,"respawn":false,"endsChapter":true}},{"id":61,"chapter":7,"beat":1,"seed":65644,"hp":134,"damage":17.6,"speed":63.0,"units":[{"id":720,"kind":2,"rank":7,"respawnMs":300000},{"id":721,"kind":7,"rank":7,"respawnMs":300000},{"id":722,"kind":0,"rank":7,"respawnMs":300000},{"id":723,"kind":5,"rank":7,"respawnMs":300000},{"id":724,"kind":10,"rank":7,"respawnMs":300000},{"id":725,"kind":3,"rank":7,"respawnMs":300000},{"id":726,"kind":8,"rank":7,"respawnMs":300000},{"id":727,"kind":1,"rank":7,"respawnMs":300000},{"id":728,"kind":6,"rank":7,"respawnMs":300000},{"id":729,"kind":11,"rank":7,"respawnMs":300000},{"id":730,"kind":4,"rank":7,"respawnMs":300000},{"id":731,"kind":9,"rank":7,"respawnMs":300000}]},{"id":62,"chapter":7,"beat":2,"seed":73563,"hp":135,"damage":17.81,"speed":63.349999999999994,"units":[{"id":732,"kind":9,"rank":7,"respawnMs":300000},{"id":733,"kind":2,"rank":7,"respawnMs":300000},{"id":734,"kind":7,"rank":7,"respawnMs":300000},{"id":735,"kind":0,"rank":7,"respawnMs":300000},{"id":736,"kind":5,"rank":7,"respawnMs":300000},{"id":737,"kind":10,"rank":7,"respawnMs":300000},{"id":738,"kind":3,"rank":7,"respawnMs":300000},{"id":739,"kind":8,"rank":7,"respawnMs":300000},{"id":740,"kind":1,"rank":7,"respawnMs":300000},{"id":741,"kind":6,"rank":7,"respawnMs":300000},{"id":742,"kind":11,"rank":7,"respawnMs":300000},{"id":743,"kind":4,"rank":7,"respawnMs":300000}]},{"id":63,"chapter":7,"beat":3,"seed":81482,"hp":137,"damage":18.02,"speed":63.7,"units":[{"id":744,"kind":4,"rank":7,"respawnMs":300000},{"id":745,"kind":9,"rank":7,"respawnMs":300000},{"id":746,"kind":2,"rank":7,"respawnMs":300000},{"id":747,"kind":7,"rank":7,"respawnMs":300000},{"id":748,"kind":0,"rank":7,"respawnMs":300000},{"id":749,"kind":5,"rank":7,"respawnMs":300000},{"id":750,"kind":10,"rank":7,"respawnMs":300000},{"id":751,"kind":3,"rank":7,"respawnMs":300000},{"id":752,"kind":8,"rank":7,"respawnMs":300000},{"id":753,"kind":1,"rank":7,"respawnMs":300000},{"id":754,"kind":6,"rank":7,"respawnMs":300000},{"id":755,"kind":11,"rank":7,"respawnMs":300000}]},{"id":64,"chapter":7,"beat":4,"seed":89401,"hp":139,"damage":18.23,"speed":64.05,"units":[{"id":756,"kind":11,"rank":7,"respawnMs":300000},{"id":757,"kind":4,"rank":7,"respawnMs":300000},{"id":758,"kind":9,"rank":7,"respawnMs":300000},{"id":759,"kind":2,"rank":7,"respawnMs":300000},{"id":760,"kind":7,"rank":7,"respawnMs":300000},{"id":761,"kind":0,"rank":7,"respawnMs":300000},{"id":762,"kind":5,"rank":7,"respawnMs":300000},{"id":763,"kind":10,"rank":7,"respawnMs":300000},{"id":764,"kind":3,"rank":7,"respawnMs":300000},{"id":765,"kind":8,"rank":7,"respawnMs":300000},{"id":766,"kind":1,"rank":7,"respawnMs":300000},{"id":767,"kind":6,"rank":7,"respawnMs":300000}]},{"id":65,"chapter":7,"beat":5,"seed":97320,"hp":141,"damage":18.44,"speed":64.4,"units":[{"id":768,"kind":6,"rank":7,"respawnMs":300000},{"id":769,"kind":11,"rank":7,"respawnMs":300000},{"id":770,"kind":4,"rank":7,"respawnMs":300000},{"id":771,"kind":9,"rank":7,"respawnMs":300000},{"id":772,"kind":2,"rank":7,"respawnMs":300000},{"id":773,"kind":7,"rank":7,"respawnMs":300000},{"id":774,"kind":0,"rank":7,"respawnMs":300000},{"id":775,"kind":5,"rank":7,"respawnMs":300000},{"id":776,"kind":10,"rank":7,"respawnMs":300000},{"id":777,"kind":3,"rank":7,"respawnMs":300000},{"id":778,"kind":8,"rank":7,"respawnMs":300000},{"id":779,"kind":1,"rank":7,"respawnMs":300000}]},{"id":66,"chapter":7,"beat":6,"seed":510,"hp":143,"damage":18.65,"speed":64.75,"units":[{"id":780,"kind":1,"rank":7,"respawnMs":300000},{"id":781,"kind":6,"rank":7,"respawnMs":300000},{"id":782,"kind":11,"rank":7,"respawnMs":300000},{"id":783,"kind":4,"rank":7,"respawnMs":300000},{"id":784,"kind":9,"rank":7,"respawnMs":300000},{"id":785,"kind":2,"rank":7,"respawnMs":300000},{"id":786,"kind":7,"rank":7,"respawnMs":300000},{"id":787,"kind":0,"rank":7,"respawnMs":300000},{"id":788,"kind":5,"rank":7,"respawnMs":300000},{"id":789,"kind":10,"rank":7,"respawnMs":300000},{"id":790,"kind":3,"rank":7,"respawnMs":300000},{"id":791,"kind":8,"rank":7,"respawnMs":300000}]},{"id":67,"chapter":7,"beat":7,"seed":8429,"hp":144,"damage":18.86,"speed":65.1,"units":[{"id":792,"kind":8,"rank":7,"respawnMs":300000},{"id":793,"kind":1,"rank":7,"respawnMs":300000},{"id":794,"kind":6,"rank":7,"respawnMs":300000},{"id":795,"kind":11,"rank":7,"respawnMs":300000},{"id":796,"kind":4,"rank":7,"respawnMs":300000},{"id":797,"kind":9,"rank":7,"respawnMs":300000},{"id":798,"kind":2,"rank":7,"respawnMs":300000},{"id":799,"kind":7,"rank":7,"respawnMs":300000},{"id":800,"kind":0,"rank":7,"respawnMs":300000},{"id":801,"kind":5,"rank":7,"respawnMs":300000},{"id":802,"kind":10,"rank":7,"respawnMs":300000},{"id":803,"kind":3,"rank":7,"respawnMs":300000}]},{"id":68,"chapter":7,"beat":8,"seed":16348,"hp":146,"damage":19.07,"speed":65.45,"units":[{"id":804,"kind":3,"rank":7,"respawnMs":300000},{"id":805,"kind":8,"rank":7,"respawnMs":300000},{"id":806,"kind":1,"rank":7,"respawnMs":300000},{"id":807,"kind":6,"rank":7,"respawnMs":300000},{"id":808,"kind":11,"rank":7,"respawnMs":300000},{"id":809,"kind":4,"rank":7,"respawnMs":300000},{"id":810,"kind":9,"rank":7,"respawnMs":300000},{"id":811,"kind":2,"rank":7,"respawnMs":300000},{"id":812,"kind":7,"rank":7,"respawnMs":300000},{"id":813,"kind":0,"rank":7,"respawnMs":300000},{"id":814,"kind":5,"rank":7,"respawnMs":300000},{"id":815,"kind":10,"rank":7,"respawnMs":300000}]},{"id":69,"chapter":7,"beat":9,"seed":24267,"hp":148,"damage":19.28,"speed":65.8,"units":[{"id":816,"kind":10,"rank":7,"respawnMs":300000},{"id":817,"kind":3,"rank":7,"respawnMs":300000},{"id":818,"kind":8,"rank":7,"respawnMs":300000},{"id":819,"kind":1,"rank":7,"respawnMs":300000},{"id":820,"kind":6,"rank":7,"respawnMs":300000},{"id":821,"kind":11,"rank":7,"respawnMs":300000},{"id":822,"kind":4,"rank":7,"respawnMs":300000},{"id":823,"kind":9,"rank":7,"respawnMs":300000},{"id":824,"kind":2,"rank":7,"respawnMs":300000},{"id":825,"kind":7,"rank":7,"respawnMs":300000},{"id":826,"kind":0,"rank":7,"respawnMs":300000},{"id":827,"kind":5,"rank":7,"respawnMs":300000}]},{"id":70,"chapter":7,"beat":10,"seed":32186,"hp":150,"damage":19.49,"speed":66.15,"units":[{"id":828,"kind":5,"rank":7,"respawnMs":300000},{"id":829,"kind":10,"rank":7,"respawnMs":300000},{"id":830,"kind":3,"rank":7,"respawnMs":300000},{"id":831,"kind":8,"rank":7,"respawnMs":300000},{"id":832,"kind":1,"rank":7,"respawnMs":300000},{"id":833,"kind":6,"rank":7,"respawnMs":300000},{"id":834,"kind":11,"rank":7,"respawnMs":300000},{"id":835,"kind":4,"rank":7,"respawnMs":300000},{"id":836,"kind":9,"rank":7,"respawnMs":300000},{"id":837,"kind":2,"rank":7,"respawnMs":300000},{"id":838,"kind":7,"rank":7,"respawnMs":300000},{"id":839,"kind":0,"rank":7,"respawnMs":300000}],"boss":{"id":7,"hp":1924,"damage":33,"phases":3,"respawn":false,"endsChapter":true}},{"id":71,"chapter":8,"beat":1,"seed":40105,"hp":152,"damage":19.7,"speed":66.5,"units":[{"id":840,"kind":1,"rank":8,"respawnMs":300000},{"id":841,"kind":6,"rank":8,"respawnMs":300000},{"id":842,"kind":11,"rank":8,"respawnMs":300000},{"id":843,"kind":4,"rank":8,"respawnMs":300000},{"id":844,"kind":9,"rank":8,"respawnMs":300000},{"id":845,"kind":2,"rank":8,"respawnMs":300000},{"id":846,"kind":7,"rank":8,"respawnMs":300000},{"id":847,"kind":0,"rank":8,"respawnMs":300000},{"id":848,"kind":5,"rank":8,"respawnMs":300000},{"id":849,"kind":10,"rank":8,"respawnMs":300000},{"id":850,"kind":3,"rank":8,"respawnMs":300000},{"id":851,"kind":8,"rank":8,"respawnMs":300000}]},{"id":72,"chapter":8,"beat":2,"seed":48024,"hp":153,"damage":19.91,"speed":66.85,"units":[{"id":852,"kind":8,"rank":8,"respawnMs":300000},{"id":853,"kind":1,"rank":8,"respawnMs":300000},{"id":854,"kind":6,"rank":8,"respawnMs":300000},{"id":855,"kind":11,"rank":8,"respawnMs":300000},{"id":856,"kind":4,"rank":8,"respawnMs":300000},{"id":857,"kind":9,"rank":8,"respawnMs":300000},{"id":858,"kind":2,"rank":8,"respawnMs":300000},{"id":859,"kind":7,"rank":8,"respawnMs":300000},{"id":860,"kind":0,"rank":8,"respawnMs":300000},{"id":861,"kind":5,"rank":8,"respawnMs":300000},{"id":862,"kind":10,"rank":8,"respawnMs":300000},{"id":863,"kind":3,"rank":8,"respawnMs":300000}]},{"id":73,"chapter":8,"beat":3,"seed":55943,"hp":155,"damage":20.12,"speed":67.2,"units":[{"id":864,"kind":3,"rank":8,"respawnMs":300000},{"id":865,"kind":8,"rank":8,"respawnMs":300000},{"id":866,"kind":1,"rank":8,"respawnMs":300000},{"id":867,"kind":6,"rank":8,"respawnMs":300000},{"id":868,"kind":11,"rank":8,"respawnMs":300000},{"id":869,"kind":4,"rank":8,"respawnMs":300000},{"id":870,"kind":9,"rank":8,"respawnMs":300000},{"id":871,"kind":2,"rank":8,"respawnMs":300000},{"id":872,"kind":7,"rank":8,"respawnMs":300000},{"id":873,"kind":0,"rank":8,"respawnMs":300000},{"id":874,"kind":5,"rank":8,"respawnMs":300000},{"id":875,"kind":10,"rank":8,"respawnMs":300000}]},{"id":74,"chapter":8,"beat":4,"seed":63862,"hp":157,"damage":20.33,"speed":67.55,"units":[{"id":876,"kind":10,"rank":8,"respawnMs":300000},{"id":877,"kind":3,"rank":8,"respawnMs":300000},{"id":878,"kind":8,"rank":8,"respawnMs":300000},{"id":879,"kind":1,"rank":8,"respawnMs":300000},{"id":880,"kind":6,"rank":8,"respawnMs":300000},{"id":881,"kind":11,"rank":8,"respawnMs":300000},{"id":882,"kind":4,"rank":8,"respawnMs":300000},{"id":883,"kind":9,"rank":8,"respawnMs":300000},{"id":884,"kind":2,"rank":8,"respawnMs":300000},{"id":885,"kind":7,"rank":8,"respawnMs":300000},{"id":886,"kind":0,"rank":8,"respawnMs":300000},{"id":887,"kind":5,"rank":8,"respawnMs":300000}]},{"id":75,"chapter":8,"beat":5,"seed":71781,"hp":159,"damage":20.54,"speed":67.9,"units":[{"id":888,"kind":5,"rank":8,"respawnMs":300000},{"id":889,"kind":10,"rank":8,"respawnMs":300000},{"id":890,"kind":3,"rank":8,"respawnMs":300000},{"id":891,"kind":8,"rank":8,"respawnMs":300000},{"id":892,"kind":1,"rank":8,"respawnMs":300000},{"id":893,"kind":6,"rank":8,"respawnMs":300000},{"id":894,"kind":11,"rank":8,"respawnMs":300000},{"id":895,"kind":4,"rank":8,"respawnMs":300000},{"id":896,"kind":9,"rank":8,"respawnMs":300000},{"id":897,"kind":2,"rank":8,"respawnMs":300000},{"id":898,"kind":7,"rank":8,"respawnMs":300000},{"id":899,"kind":0,"rank":8,"respawnMs":300000}]},{"id":76,"chapter":8,"beat":6,"seed":79700,"hp":161,"damage":20.75,"speed":68.25,"units":[{"id":900,"kind":0,"rank":8,"respawnMs":300000},{"id":901,"kind":5,"rank":8,"respawnMs":300000},{"id":902,"kind":10,"rank":8,"respawnMs":300000},{"id":903,"kind":3,"rank":8,"respawnMs":300000},{"id":904,"kind":8,"rank":8,"respawnMs":300000},{"id":905,"kind":1,"rank":8,"respawnMs":300000},{"id":906,"kind":6,"rank":8,"respawnMs":300000},{"id":907,"kind":11,"rank":8,"respawnMs":300000},{"id":908,"kind":4,"rank":8,"respawnMs":300000},{"id":909,"kind":9,"rank":8,"respawnMs":300000},{"id":910,"kind":2,"rank":8,"respawnMs":300000},{"id":911,"kind":7,"rank":8,"respawnMs":300000}]},{"id":77,"chapter":8,"beat":7,"seed":87619,"hp":162,"damage":20.96,"speed":68.6,"units":[{"id":912,"kind":7,"rank":8,"respawnMs":300000},{"id":913,"kind":0,"rank":8,"respawnMs":300000},{"id":914,"kind":5,"rank":8,"respawnMs":300000},{"id":915,"kind":10,"rank":8,"respawnMs":300000},{"id":916,"kind":3,"rank":8,"respawnMs":300000},{"id":917,"kind":8,"rank":8,"respawnMs":300000},{"id":918,"kind":1,"rank":8,"respawnMs":300000},{"id":919,"kind":6,"rank":8,"respawnMs":300000},{"id":920,"kind":11,"rank":8,"respawnMs":300000},{"id":921,"kind":4,"rank":8,"respawnMs":300000},{"id":922,"kind":9,"rank":8,"respawnMs":300000},{"id":923,"kind":2,"rank":8,"respawnMs":300000}]},{"id":78,"chapter":8,"beat":8,"seed":95538,"hp":164,"damage":21.17,"speed":68.95,"units":[{"id":924,"kind":2,"rank":8,"respawnMs":300000},{"id":925,"kind":7,"rank":8,"respawnMs":300000},{"id":926,"kind":0,"rank":8,"respawnMs":300000},{"id":927,"kind":5,"rank":8,"respawnMs":300000},{"id":928,"kind":10,"rank":8,"respawnMs":300000},{"id":929,"kind":3,"rank":8,"respawnMs":300000},{"id":930,"kind":8,"rank":8,"respawnMs":300000},{"id":931,"kind":1,"rank":8,"respawnMs":300000},{"id":932,"kind":6,"rank":8,"respawnMs":300000},{"id":933,"kind":11,"rank":8,"respawnMs":300000},{"id":934,"kind":4,"rank":8,"respawnMs":300000},{"id":935,"kind":9,"rank":8,"respawnMs":300000}]},{"id":79,"chapter":8,"beat":9,"seed":103457,"hp":166,"damage":21.38,"speed":69.3,"units":[{"id":936,"kind":9,"rank":8,"respawnMs":300000},{"id":937,"kind":2,"rank":8,"respawnMs":300000},{"id":938,"kind":7,"rank":8,"respawnMs":300000},{"id":939,"kind":0,"rank":8,"respawnMs":300000},{"id":940,"kind":5,"rank":8,"respawnMs":300000},{"id":941,"kind":10,"rank":8,"respawnMs":300000},{"id":942,"kind":3,"rank":8,"respawnMs":300000},{"id":943,"kind":8,"rank":8,"respawnMs":300000},{"id":944,"kind":1,"rank":8,"respawnMs":300000},{"id":945,"kind":6,"rank":8,"respawnMs":300000},{"id":946,"kind":11,"rank":8,"respawnMs":300000},{"id":947,"kind":4,"rank":8,"respawnMs":300000}]},{"id":80,"chapter":8,"beat":10,"seed":6647,"hp":168,"damage":21.59,"speed":69.65,"units":[{"id":948,"kind":4,"rank":8,"respawnMs":300000},{"id":949,"kind":9,"rank":8,"respawnMs":300000},{"id":950,"kind":2,"rank":8,"respawnMs":300000},{"id":951,"kind":7,"rank":8,"respawnMs":300000},{"id":952,"kind":0,"rank":8,"respawnMs":300000},{"id":953,"kind":5,"rank":8,"respawnMs":300000},{"id":954,"kind":10,"rank":8,"respawnMs":300000},{"id":955,"kind":3,"rank":8,"respawnMs":300000},{"id":956,"kind":8,"rank":8,"respawnMs":300000},{"id":957,"kind":1,"rank":8,"respawnMs":300000},{"id":958,"kind":6,"rank":8,"respawnMs":300000},{"id":959,"kind":11,"rank":8,"respawnMs":300000}],"boss":{"id":8,"hp":2296,"damage":36,"phases":3,"respawn":false,"endsChapter":true}},{"id":81,"chapter":9,"beat":1,"seed":14566,"hp":170,"damage":21.8,"speed":70.0,"units":[{"id":960,"kind":0,"rank":9,"respawnMs":300000},{"id":961,"kind":5,"rank":9,"respawnMs":300000},{"id":962,"kind":10,"rank":9,"respawnMs":300000},{"id":963,"kind":3,"rank":9,"respawnMs":300000},{"id":964,"kind":8,"rank":9,"respawnMs":300000},{"id":965,"kind":1,"rank":9,"respawnMs":300000},{"id":966,"kind":6,"rank":9,"respawnMs":300000},{"id":967,"kind":11,"rank":9,"respawnMs":300000},{"id":968,"kind":4,"rank":9,"respawnMs":300000},{"id":969,"kind":9,"rank":9,"respawnMs":300000},{"id":970,"kind":2,"rank":9,"respawnMs":300000},{"id":971,"kind":7,"rank":9,"respawnMs":300000}]},{"id":82,"chapter":9,"beat":2,"seed":22485,"hp":171,"damage":22.01,"speed":70.35,"units":[{"id":972,"kind":7,"rank":9,"respawnMs":300000},{"id":973,"kind":0,"rank":9,"respawnMs":300000},{"id":974,"kind":5,"rank":9,"respawnMs":300000},{"id":975,"kind":10,"rank":9,"respawnMs":300000},{"id":976,"kind":3,"rank":9,"respawnMs":300000},{"id":977,"kind":8,"rank":9,"respawnMs":300000},{"id":978,"kind":1,"rank":9,"respawnMs":300000},{"id":979,"kind":6,"rank":9,"respawnMs":300000},{"id":980,"kind":11,"rank":9,"respawnMs":300000},{"id":981,"kind":4,"rank":9,"respawnMs":300000},{"id":982,"kind":9,"rank":9,"respawnMs":300000},{"id":983,"kind":2,"rank":9,"respawnMs":300000}]},{"id":83,"chapter":9,"beat":3,"seed":30404,"hp":173,"damage":22.22,"speed":70.7,"units":[{"id":984,"kind":2,"rank":9,"respawnMs":300000},{"id":985,"kind":7,"rank":9,"respawnMs":300000},{"id":986,"kind":0,"rank":9,"respawnMs":300000},{"id":987,"kind":5,"rank":9,"respawnMs":300000},{"id":988,"kind":10,"rank":9,"respawnMs":300000},{"id":989,"kind":3,"rank":9,"respawnMs":300000},{"id":990,"kind":8,"rank":9,"respawnMs":300000},{"id":991,"kind":1,"rank":9,"respawnMs":300000},{"id":992,"kind":6,"rank":9,"respawnMs":300000},{"id":993,"kind":11,"rank":9,"respawnMs":300000},{"id":994,"kind":4,"rank":9,"respawnMs":300000},{"id":995,"kind":9,"rank":9,"respawnMs":300000}]},{"id":84,"chapter":9,"beat":4,"seed":38323,"hp":175,"damage":22.43,"speed":71.05,"units":[{"id":996,"kind":9,"rank":9,"respawnMs":300000},{"id":997,"kind":2,"rank":9,"respawnMs":300000},{"id":998,"kind":7,"rank":9,"respawnMs":300000},{"id":999,"kind":0,"rank":9,"respawnMs":300000},{"id":1000,"kind":5,"rank":9,"respawnMs":300000},{"id":1001,"kind":10,"rank":9,"respawnMs":300000},{"id":1002,"kind":3,"rank":9,"respawnMs":300000},{"id":1003,"kind":8,"rank":9,"respawnMs":300000},{"id":1004,"kind":1,"rank":9,"respawnMs":300000},{"id":1005,"kind":6,"rank":9,"respawnMs":300000},{"id":1006,"kind":11,"rank":9,"respawnMs":300000},{"id":1007,"kind":4,"rank":9,"respawnMs":300000}]},{"id":85,"chapter":9,"beat":5,"seed":46242,"hp":177,"damage":22.64,"speed":71.4,"units":[{"id":1008,"kind":4,"rank":9,"respawnMs":300000},{"id":1009,"kind":9,"rank":9,"respawnMs":300000},{"id":1010,"kind":2,"rank":9,"respawnMs":300000},{"id":1011,"kind":7,"rank":9,"respawnMs":300000},{"id":1012,"kind":0,"rank":9,"respawnMs":300000},{"id":1013,"kind":5,"rank":9,"respawnMs":300000},{"id":1014,"kind":10,"rank":9,"respawnMs":300000},{"id":1015,"kind":3,"rank":9,"respawnMs":300000},{"id":1016,"kind":8,"rank":9,"respawnMs":300000},{"id":1017,"kind":1,"rank":9,"respawnMs":300000},{"id":1018,"kind":6,"rank":9,"respawnMs":300000},{"id":1019,"kind":11,"rank":9,"respawnMs":300000}]},{"id":86,"chapter":9,"beat":6,"seed":54161,"hp":179,"damage":22.85,"speed":71.75,"units":[{"id":1020,"kind":11,"rank":9,"respawnMs":300000},{"id":1021,"kind":4,"rank":9,"respawnMs":300000},{"id":1022,"kind":9,"rank":9,"respawnMs":300000},{"id":1023,"kind":2,"rank":9,"respawnMs":300000},{"id":1024,"kind":7,"rank":9,"respawnMs":300000},{"id":1025,"kind":0,"rank":9,"respawnMs":300000},{"id":1026,"kind":5,"rank":9,"respawnMs":300000},{"id":1027,"kind":10,"rank":9,"respawnMs":300000},{"id":1028,"kind":3,"rank":9,"respawnMs":300000},{"id":1029,"kind":8,"rank":9,"respawnMs":300000},{"id":1030,"kind":1,"rank":9,"respawnMs":300000},{"id":1031,"kind":6,"rank":9,"respawnMs":300000}]},{"id":87,"chapter":9,"beat":7,"seed":62080,"hp":180,"damage":23.06,"speed":72.1,"units":[{"id":1032,"kind":6,"rank":9,"respawnMs":300000},{"id":1033,"kind":11,"rank":9,"respawnMs":300000},{"id":1034,"kind":4,"rank":9,"respawnMs":300000},{"id":1035,"kind":9,"rank":9,"respawnMs":300000},{"id":1036,"kind":2,"rank":9,"respawnMs":300000},{"id":1037,"kind":7,"rank":9,"respawnMs":300000},{"id":1038,"kind":0,"rank":9,"respawnMs":300000},{"id":1039,"kind":5,"rank":9,"respawnMs":300000},{"id":1040,"kind":10,"rank":9,"respawnMs":300000},{"id":1041,"kind":3,"rank":9,"respawnMs":300000},{"id":1042,"kind":8,"rank":9,"respawnMs":300000},{"id":1043,"kind":1,"rank":9,"respawnMs":300000}]},{"id":88,"chapter":9,"beat":8,"seed":69999,"hp":182,"damage":23.27,"speed":72.45,"units":[{"id":1044,"kind":1,"rank":9,"respawnMs":300000},{"id":1045,"kind":6,"rank":9,"respawnMs":300000},{"id":1046,"kind":11,"rank":9,"respawnMs":300000},{"id":1047,"kind":4,"rank":9,"respawnMs":300000},{"id":1048,"kind":9,"rank":9,"respawnMs":300000},{"id":1049,"kind":2,"rank":9,"respawnMs":300000},{"id":1050,"kind":7,"rank":9,"respawnMs":300000},{"id":1051,"kind":0,"rank":9,"respawnMs":300000},{"id":1052,"kind":5,"rank":9,"respawnMs":300000},{"id":1053,"kind":10,"rank":9,"respawnMs":300000},{"id":1054,"kind":3,"rank":9,"respawnMs":300000},{"id":1055,"kind":8,"rank":9,"respawnMs":300000}]},{"id":89,"chapter":9,"beat":9,"seed":77918,"hp":184,"damage":23.48,"speed":72.8,"units":[{"id":1056,"kind":8,"rank":9,"respawnMs":300000},{"id":1057,"kind":1,"rank":9,"respawnMs":300000},{"id":1058,"kind":6,"rank":9,"respawnMs":300000},{"id":1059,"kind":11,"rank":9,"respawnMs":300000},{"id":1060,"kind":4,"rank":9,"respawnMs":300000},{"id":1061,"kind":9,"rank":9,"respawnMs":300000},{"id":1062,"kind":2,"rank":9,"respawnMs":300000},{"id":1063,"kind":7,"rank":9,"respawnMs":300000},{"id":1064,"kind":0,"rank":9,"respawnMs":300000},{"id":1065,"kind":5,"rank":9,"respawnMs":300000},{"id":1066,"kind":10,"rank":9,"respawnMs":300000},{"id":1067,"kind":3,"rank":9,"respawnMs":300000}]},{"id":90,"chapter":9,"beat":10,"seed":85837,"hp":186,"damage":23.69,"speed":73.15,"units":[{"id":1068,"kind":3,"rank":9,"respawnMs":300000},{"id":1069,"kind":8,"rank":9,"respawnMs":300000},{"id":1070,"kind":1,"rank":9,"respawnMs":300000},{"id":1071,"kind":6,"rank":9,"respawnMs":300000},{"id":1072,"kind":11,"rank":9,"respawnMs":300000},{"id":1073,"kind":4,"rank":9,"respawnMs":300000},{"id":1074,"kind":9,"rank":9,"respawnMs":300000},{"id":1075,"kind":2,"rank":9,"respawnMs":300000},{"id":1076,"kind":7,"rank":9,"respawnMs":300000},{"id":1077,"kind":0,"rank":9,"respawnMs":300000},{"id":1078,"kind":5,"rank":9,"respawnMs":300000},{"id":1079,"kind":10,"rank":9,"respawnMs":300000}],"boss":{"id":9,"hp":2696,"damage":39,"phases":3,"respawn":false,"endsChapter":true}},{"id":91,"chapter":10,"beat":1,"seed":93756,"hp":188,"damage":23.9,"speed":73.5,"units":[{"id":1080,"kind":11,"rank":10,"respawnMs":300000},{"id":1081,"kind":4,"rank":10,"respawnMs":300000},{"id":1082,"kind":9,"rank":10,"respawnMs":300000},{"id":1083,"kind":2,"rank":10,"respawnMs":300000},{"id":1084,"kind":7,"rank":10,"respawnMs":300000},{"id":1085,"kind":0,"rank":10,"respawnMs":300000},{"id":1086,"kind":5,"rank":10,"respawnMs":300000},{"id":1087,"kind":10,"rank":10,"respawnMs":300000},{"id":1088,"kind":3,"rank":10,"respawnMs":300000},{"id":1089,"kind":8,"rank":10,"respawnMs":300000},{"id":1090,"kind":1,"rank":10,"respawnMs":300000},{"id":1091,"kind":6,"rank":10,"respawnMs":300000}]},{"id":92,"chapter":10,"beat":2,"seed":101675,"hp":189,"damage":24.11,"speed":73.85,"units":[{"id":1092,"kind":6,"rank":10,"respawnMs":300000},{"id":1093,"kind":11,"rank":10,"respawnMs":300000},{"id":1094,"kind":4,"rank":10,"respawnMs":300000},{"id":1095,"kind":9,"rank":10,"respawnMs":300000},{"id":1096,"kind":2,"rank":10,"respawnMs":300000},{"id":1097,"kind":7,"rank":10,"respawnMs":300000},{"id":1098,"kind":0,"rank":10,"respawnMs":300000},{"id":1099,"kind":5,"rank":10,"respawnMs":300000},{"id":1100,"kind":10,"rank":10,"respawnMs":300000},{"id":1101,"kind":3,"rank":10,"respawnMs":300000},{"id":1102,"kind":8,"rank":10,"respawnMs":300000},{"id":1103,"kind":1,"rank":10,"respawnMs":300000}]},{"id":93,"chapter":10,"beat":3,"seed":4865,"hp":191,"damage":24.32,"speed":74.19999999999999,"units":[{"id":1104,"kind":1,"rank":10,"respawnMs":300000},{"id":1105,"kind":6,"rank":10,"respawnMs":300000},{"id":1106,"kind":11,"rank":10,"respawnMs":300000},{"id":1107,"kind":4,"rank":10,"respawnMs":300000},{"id":1108,"kind":9,"rank":10,"respawnMs":300000},{"id":1109,"kind":2,"rank":10,"respawnMs":300000},{"id":1110,"kind":7,"rank":10,"respawnMs":300000},{"id":1111,"kind":0,"rank":10,"respawnMs":300000},{"id":1112,"kind":5,"rank":10,"respawnMs":300000},{"id":1113,"kind":10,"rank":10,"respawnMs":300000},{"id":1114,"kind":3,"rank":10,"respawnMs":300000},{"id":1115,"kind":8,"rank":10,"respawnMs":300000}]},{"id":94,"chapter":10,"beat":4,"seed":12784,"hp":193,"damage":24.53,"speed":74.55,"units":[{"id":1116,"kind":8,"rank":10,"respawnMs":300000},{"id":1117,"kind":1,"rank":10,"respawnMs":300000},{"id":1118,"kind":6,"rank":10,"respawnMs":300000},{"id":1119,"kind":11,"rank":10,"respawnMs":300000},{"id":1120,"kind":4,"rank":10,"respawnMs":300000},{"id":1121,"kind":9,"rank":10,"respawnMs":300000},{"id":1122,"kind":2,"rank":10,"respawnMs":300000},{"id":1123,"kind":7,"rank":10,"respawnMs":300000},{"id":1124,"kind":0,"rank":10,"respawnMs":300000},{"id":1125,"kind":5,"rank":10,"respawnMs":300000},{"id":1126,"kind":10,"rank":10,"respawnMs":300000},{"id":1127,"kind":3,"rank":10,"respawnMs":300000}]},{"id":95,"chapter":10,"beat":5,"seed":20703,"hp":195,"damage":24.74,"speed":74.9,"units":[{"id":1128,"kind":3,"rank":10,"respawnMs":300000},{"id":1129,"kind":8,"rank":10,"respawnMs":300000},{"id":1130,"kind":1,"rank":10,"respawnMs":300000},{"id":1131,"kind":6,"rank":10,"respawnMs":300000},{"id":1132,"kind":11,"rank":10,"respawnMs":300000},{"id":1133,"kind":4,"rank":10,"respawnMs":300000},{"id":1134,"kind":9,"rank":10,"respawnMs":300000},{"id":1135,"kind":2,"rank":10,"respawnMs":300000},{"id":1136,"kind":7,"rank":10,"respawnMs":300000},{"id":1137,"kind":0,"rank":10,"respawnMs":300000},{"id":1138,"kind":5,"rank":10,"respawnMs":300000},{"id":1139,"kind":10,"rank":10,"respawnMs":300000}]},{"id":96,"chapter":10,"beat":6,"seed":28622,"hp":197,"damage":24.95,"speed":75.25,"units":[{"id":1140,"kind":10,"rank":10,"respawnMs":300000},{"id":1141,"kind":3,"rank":10,"respawnMs":300000},{"id":1142,"kind":8,"rank":10,"respawnMs":300000},{"id":1143,"kind":1,"rank":10,"respawnMs":300000},{"id":1144,"kind":6,"rank":10,"respawnMs":300000},{"id":1145,"kind":11,"rank":10,"respawnMs":300000},{"id":1146,"kind":4,"rank":10,"respawnMs":300000},{"id":1147,"kind":9,"rank":10,"respawnMs":300000},{"id":1148,"kind":2,"rank":10,"respawnMs":300000},{"id":1149,"kind":7,"rank":10,"respawnMs":300000},{"id":1150,"kind":0,"rank":10,"respawnMs":300000},{"id":1151,"kind":5,"rank":10,"respawnMs":300000}]},{"id":97,"chapter":10,"beat":7,"seed":36541,"hp":198,"damage":25.16,"speed":75.6,"units":[{"id":1152,"kind":5,"rank":10,"respawnMs":300000},{"id":1153,"kind":10,"rank":10,"respawnMs":300000},{"id":1154,"kind":3,"rank":10,"respawnMs":300000},{"id":1155,"kind":8,"rank":10,"respawnMs":300000},{"id":1156,"kind":1,"rank":10,"respawnMs":300000},{"id":1157,"kind":6,"rank":10,"respawnMs":300000},{"id":1158,"kind":11,"rank":10,"respawnMs":300000},{"id":1159,"kind":4,"rank":10,"respawnMs":300000},{"id":1160,"kind":9,"rank":10,"respawnMs":300000},{"id":1161,"kind":2,"rank":10,"respawnMs":300000},{"id":1162,"kind":7,"rank":10,"respawnMs":300000},{"id":1163,"kind":0,"rank":10,"respawnMs":300000}]},{"id":98,"chapter":10,"beat":8,"seed":44460,"hp":200,"damage":25.37,"speed":75.94999999999999,"units":[{"id":1164,"kind":0,"rank":10,"respawnMs":300000},{"id":1165,"kind":5,"rank":10,"respawnMs":300000},{"id":1166,"kind":10,"rank":10,"respawnMs":300000},{"id":1167,"kind":3,"rank":10,"respawnMs":300000},{"id":1168,"kind":8,"rank":10,"respawnMs":300000},{"id":1169,"kind":1,"rank":10,"respawnMs":300000},{"id":1170,"kind":6,"rank":10,"respawnMs":300000},{"id":1171,"kind":11,"rank":10,"respawnMs":300000},{"id":1172,"kind":4,"rank":10,"respawnMs":300000},{"id":1173,"kind":9,"rank":10,"respawnMs":300000},{"id":1174,"kind":2,"rank":10,"respawnMs":300000},{"id":1175,"kind":7,"rank":10,"respawnMs":300000}]},{"id":99,"chapter":10,"beat":9,"seed":52379,"hp":202,"damage":25.58,"speed":76.3,"units":[{"id":1176,"kind":7,"rank":10,"respawnMs":300000},{"id":1177,"kind":0,"rank":10,"respawnMs":300000},{"id":1178,"kind":5,"rank":10,"respawnMs":300000},{"id":1179,"kind":10,"rank":10,"respawnMs":300000},{"id":1180,"kind":3,"rank":10,"respawnMs":300000},{"id":1181,"kind":8,"rank":10,"respawnMs":300000},{"id":1182,"kind":1,"rank":10,"respawnMs":300000},{"id":1183,"kind":6,"rank":10,"respawnMs":300000},{"id":1184,"kind":11,"rank":10,"respawnMs":300000},{"id":1185,"kind":4,"rank":10,"respawnMs":300000},{"id":1186,"kind":9,"rank":10,"respawnMs":300000},{"id":1187,"kind":2,"rank":10,"respawnMs":300000}]},{"id":100,"chapter":10,"beat":10,"seed":60298,"hp":204,"damage":25.79,"speed":76.65,"units":[{"id":1188,"kind":2,"rank":10,"respawnMs":300000},{"id":1189,"kind":7,"rank":10,"respawnMs":300000},{"id":1190,"kind":0,"rank":10,"respawnMs":300000},{"id":1191,"kind":5,"rank":10,"respawnMs":300000},{"id":1192,"kind":10,"rank":10,"respawnMs":300000},{"id":1193,"kind":3,"rank":10,"respawnMs":300000},{"id":1194,"kind":8,"rank":10,"respawnMs":300000},{"id":1195,"kind":1,"rank":10,"respawnMs":300000},{"id":1196,"kind":6,"rank":10,"respawnMs":300000},{"id":1197,"kind":11,"rank":10,"respawnMs":300000},{"id":1198,"kind":4,"rank":10,"respawnMs":300000},{"id":1199,"kind":9,"rank":10,"respawnMs":300000}],"boss":{"id":10,"hp":3124,"damage":42,"phases":3,"respawn":false,"endsChapter":true}}],"design":{"G01":{"blade":"5","heal":"8","radius":"58","wave":"7"},"S01":{"dodge":"18","vitality":"25","ward":"12","warning":"1000"},"G02":{"abbot":"cross","ferry":"tide","serpent":"venom","stag":"bound","stone":"siege"},"S02":{"dragon":"breath","king":"throne","queen":"crystal","raven":"flight","smith":"bolt"},"G04":{"boat":"song","diver":"sister","hunter":"mercy","mason":"siege","scribe":"tax"},"S04":{"ash":"book","crow":"seal","ice":"seed","iron":"tear","lost":"face"},"G05":{"c1":"trail","c2":"farewell","c3":"wall","c4":"breath","c5":"fire"},"S05":{"c10":"guard","c6":"bard","c7":"son","c8":"scout","c9":"baker"},"G06":{"burst":"crown","echo":"3","orbit":"spark","sigil":"hex"},"S06":{"gear":"gold","halo":"star","ore":"violet","skill":"cyan"},"G06Rig":{"bound":"crouch","breath":"recoil","coil":"sway","eclipse":"backhand","flight":"spread"},"S06Rig":{"anticipation":"70","cloak":"12","lean":"12","stride":"34","wings":"18"}}};
const TEAM17={"G01":{"baseSpeed":"325","aggro":"295","cap":"8","heal":"2"},"S01":{"spawn":"stagger","pace":"steady","hardHP":"120"},"G02":{"wolf":"bite","archer":"double","knight":"charge"},"S02":{"web":"slow","mage":"mend","born":"flank"},"G04":{"guide":"Cai","place":"tower"},"S04":{"omen":"shadow","cause":"spell"},"G05":{"faction":"guard","slogan":"night"},"S05":{"rookie":"haven","veteran":"warden","master":"crown"},"G06":{"trail":"frost","mark":"diamond","banner":"spike"},"S06":{"stride":"40","flap":"18","windup":"15"},"H10":{"scarf":"ivory","stance":"guard","follow":"snap","keys":[[-1,-1,1],[-4,-12,3],[4,12,-3],[1,1,-1]]},"N11":{"gait":"prowl","glow":"cyan","cast":"sweep","keys":[[-1,-1,1],[-4,-12,3],[4,12,-3],[1,1,-1]]},"B12":{"regalia":"thorns","poise":"tower","finish":"bow","keys":[[-3,1,1],[-4,12,3],[4,-12,-3],[1,-1,-1]]}};
function difficultyScale(mode) {
  return mode === 0 ? 65 : mode === 1 ? 100 : mode === 2 ? 135 : null;
}

function formationRole(index) {
  return Math.floor(index / 12);
}


// Dictionaries contain source text only. Translation never modifies game data or HTML.
let lang17='vi';
const phrases17=new Map(),heads17=new Map(),cache17=new Map();
function register17(dictionary){
 for(const [key,value] of Object.entries(dictionary)){
  if(!key||typeof value!=='string')continue;
  if(!phrases17.has(key)){
   if(!heads17.has(key[0]))heads17.set(key[0],[]);
   heads17.get(key[0]).push(key)
  }
  phrases17.set(key,value)
 }
 for(const list of heads17.values())list.sort((a,b)=>b.length-a.length);
 cache17.clear()
}
function tr(s){
 if(lang17!=='en'||typeof s!=='string'||!s)return s;
 if(phrases17.has(s))return phrases17.get(s);
 if(cache17.has(s))return cache17.get(s);
 let result='';
 for(let i=0;i<s.length;){
  const phrase=heads17.get(s[i])?.find(v=>s.startsWith(v,i));
  if(phrase){result+=phrases17.get(phrase);i+=phrase.length}
  else result+=s[i++]
 }
 if(cache17.size>1536)cache17.clear();
 cache17.set(s,result);return result
}


function cadence(stage,chapter){if(stage>=3)return 1;if(stage>=2||chapter>=6)return 2;return 3;}

function upgradeCost(level) {
 return Number.isInteger(level)&&level>=1&&level<50?1:0
}

function reborn(m, now) {
  return Number.isFinite(m.deadAt) && m.deadAt >= 0 && !m.boss && m.hp <= 0 && Number.isFinite(now) && now - m.deadAt >= 300000;
}
function phase(hp, max, chapter) {
    if (hp <= 0 || max <= 0) return 0;
    if (chapter >= 6 && hp * 100 <= max * 25) return 3;
    if (hp * 100 <= max * 55) return 2;
    return 1;
}
const LEGACY={
 "G05": {
  "witness": [
   "smith",
   "widow",
   "page"
  ],
  "proof": [
   "wax",
   "ledger",
   "scar"
  ],
  "liar": [
   "abbot",
   "regent",
   "queen"
  ]
 },
 "S04": {
  "boatman": [
   "blind",
   "child",
   "monk"
  ],
  "toll": [
   "name",
   "shadow",
   "voice"
  ],
  "sign": [
   "reflection",
   "footprints",
   "breath"
  ]
 },
 "S06": {
  "cloak": [
   "red",
   "gold",
   "ivory"
  ],
  "weapon": [
   "sword",
   "spear",
   "axe"
  ],
  "aura": [
   "aqua",
   "amber",
   "violet"
  ]
 },
 "S01": {
  "hp": [
   "26",
   "29",
   "32"
  ],
  "step": [
   "1.8",
   "2.0",
   "2.2"
  ],
  "hit": [
   "5",
   "6",
   "7"
  ],
  "boss": [
   "280",
   "310",
   "340"
  ]
 },
 "G06": {
  "palette": [
   "midnight",
   "storm",
   "pine"
  ],
  "crest": [
   "bell",
   "stag",
   "chalice"
  ],
  "light": [
   "eclipse",
   "crescent",
   "dawn"
  ]
 },
 "S05": {
  "free": [
   "birds",
   "boats",
   "dawn"
  ],
  "keep": [
   "crown",
   "snow",
   "silence"
  ],
  "third": [
   "duet",
   "garden",
   "cradle"
  ]
 },
 "S02": {
  "two": [
   "ring",
   "fan"
  ],
  "four": [
   "drain",
   "mend"
  ],
  "six": [
   "fan",
   "cross"
  ],
  "eight": [
   "cross",
   "ring"
  ],
  "ten": [
   "nova",
   "spiral"
  ]
 },
 "G01": {
  "hp": [
   "120",
   "130",
   "140"
  ],
  "hit": [
   "14",
   "15",
   "16"
  ],
  "wave": [
   "3800",
   "4200",
   "4600"
  ],
  "flask": [
   "36",
   "42",
   "48"
  ]
 },
 "G04": {
  "keepsake": [
   "key",
   "comb",
   "thimble"
  ],
  "clue": [
   "initial",
   "tooth",
   "notch"
  ],
  "place": [
   "well",
   "orchard",
   "chapel"
  ]
 },
 "G02": {
  "hound": [
   "leap",
   "rush"
  ],
  "warden": [
   "shield",
   "charge"
  ],
  "archer": [
   "kite",
   "double"
  ],
  "ghost": [
   "blink",
   "drain"
  ],
  "druid": [
   "mend",
   "curse"
  ]
 }
};

const W=1152,H=620,TAU=2*Math.PI,clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const TYPES=[
 ['Lang xám','Lao thẳng khi thấy con mồi.',.93,1.37,15],
 ['Lính khiên','Chịu ít sát thương từ phía trước, trừ sóng chuông.',1.45,.81,20],
 ['Cung thủ gai','Giữ khoảng cách, ngắm trước khi bắn.',.88,.84,16],
 ['Hồn lạnh','Hút máu hoặc dịch chuyển sau lưng.',.81,1.17,15],
 ['Tu sĩ sương','Chữa đồng đội hoặc rải vùng nguyền.',1.08,.73,18],
 ['Quạ mỏ sắt','Vờn quanh rồi bổ xuống.',.79,1.45,15],
 ['Lính xương','Tấn công hai nhịp liên tiếp.',1.2,.92,17],
 ['Cóc đầm lầy','Phun đầm độc, chậm nhưng nguy hiểm.',1.32,.7,20],
 ['Dơi đỏ','Bám sườn và rút máu.',.72,1.54,14],
 ['Kỵ sĩ lưu đày','Phi nước đại dọc đường cảnh báo.',1.38,.98,21],
 ['Đốm lửa ma','Bắn cầu lửa ra nhiều hướng.',.76,.91,15],
 ['Nhện dệt đêm','Giăng tơ làm chậm bước chân.',.91,1.15,16]
];
const BOSSES=['Hươu Gác Mộ','Lão Lái Đò','Hiệp Sĩ Đá','Mãng Xà Hồ Sâu','Viện Trưởng Đỏ','Nữ Vương Sương','Thợ Rèn Sấm','Kỵ Sĩ Quạ','Rồng Tro','Vua Không Tên'];
const GIFTS=['Thương','Giáp','Chuông'];
// A map's twelve family templates expand to 11 companies of 12 independently
// identified actors. The count and the per-actor kill record are both persisted.
const MOB_COUNT=132;
const FIELD_W=W*3;
const FIELD_H=H*3;
const MODES=['easy','normal','hard'];
const VARIANTS=[
 ['Rừng Thẳm','Giữ địa bàn, di chuyển theo vòng tuần tra.'],
 ['Thiết Giáp','Giáp dày giảm đòn thường. Sóng chuông xuyên giáp.'],
 ['Băng Lam','Đòn trúng khiến bước chân nặng hơn.'],
 ['Tro Đỏ','Bùng lửa tại chỗ sau khi gục ngã.'],
 ['Dạ Tinh','Đánh vòng sườn thay vì đuổi thẳng.'],
 ['Hoàng Kim','Rút ngắn thời gian nghỉ giữa hai đòn.'],
 ['Huyết Nguyệt','Hút sinh lực mỗi lần gây sát thương.'],
 ['Gió Lốc','Di chuyển nhanh, truy đuổi xa hơn.'],
 ['Độc Nha','Rải độc tại vị trí đang nhắm đến.'],
 ['Sấm Tím','Gọi thêm một tia sét sau mỗi hai đòn.'],
 ['Vương Miện','Được giáp hộ mệnh hoặc lính hộ vệ khi giao chiến.']
];
const FAMILY_SKILLS=[
 ['rush','rend','leap'],['shield','charge','bash'],['double','kite','pierce'],
 ['blink','drain','chill'],['mend','curse','thorns'],['swoop','rush','talons'],
 ['twice','bash','cleave'],['venom','spit','mire'],['drain','leap','sonic'],
 ['charge','lance','cleave'],['fire','spiral','ember'],['web','venom','snare']
];
const ELITE_SKILLS=['howl','bulwark','rain','shade','wisp','feather','scythe','geyser','hunger','trample','flare','cocoon'];
const SKILL_TITLES={
 howl:'Tiếng hú bầy đàn',bulwark:'Thành lũy',rain:'Mưa tên',shade:'Phân bóng',wisp:'Đèn dẫn hồn',
 feather:'Mưa lông vũ',scythe:'Lưỡi hái',geyser:'Suối độc',hunger:'Cơn khát',trample:'Giày xéo',flare:'Bùng cháy',cocoon:'Kén tơ',
 rush:'Vồ mồi',rend:'Cắn xé',leap:'Nhảy chồm',shield:'Đập khiên',charge:'Húc thẳng',bash:'Phá thế',
 double:'Song tiễn',fan:'Quạt tên',kite:'Lùi bắn',pierce:'Tên xuyên giáp',blink:'Bước ma',drain:'Hút máu',
 chill:'Hơi lạnh',mend:'Chữa lành',curse:'Lời nguyền',thorns:'Gai nhọn',swoop:'Bổ nhào',talons:'Vuốt chéo',
 twice:'Chém đôi',cleave:'Chém ngang',venom:'Dịch độc',spit:'Phun axít',mire:'Đầm lầy',sonic:'Siêu âm',
 lance:'Đâm thương',fire:'Hỏa cầu',spiral:'Lửa xoáy',ember:'Than hồng',web:'Tơ độc',snare:'Bẫy tơ'
};
function mobInfo(kind,variant){
 let ids=FAMILY_SKILLS[kind].slice(),a=TEAM17.G02||{},b=TEAM17.S02||{};
 if(kind===0&&a.wolf==='bite')ids=['rend','leap','rush'];
 if(kind===2&&a.archer==='fan')ids[0]='fan';
 if(kind===4&&b.mage==='curse')ids=['curse','thorns','mend'];
 if(kind===9&&a.knight==='cleave')ids=['cleave','charge','lance'];
 // Six different permutations in the first six companies. Five elite
 // companies insert one family-specific skill and change its position.
 if(variant>=6)ids[1]=ELITE_SKILLS[kind];
 if(variant%2)ids.reverse();
 ids.push(...ids.splice(0,Math.floor(variant/2)%3));
 return {name:TYPES[kind][0]+' · '+VARIANTS[variant][0],trait:VARIANTS[variant][1],
  ranged:[2,4,7,10,11].includes(kind),ids,skills:ids.map(k=>SKILL_TITLES[k])}
}
function expandMap(m){
 if(m.units.length===MOB_COUNT)return m;
 return {...m,units:Array.from({length:MOB_COUNT},(_,j)=>({
   id:(m.id-1)*MOB_COUNT+j,kind:m.units[j%12].kind,variant:formationRole(j),
   rank:m.chapter,respawnMs:300000
  }))}
}
function difficultyHP(mode){
 return mode==='easy'?.78:mode==='hard'?Number(TEAM17.S01?.hardHP||120)/100:1
}
function validateWorld(w){
 if(w?.format==='avalon-15')w={...w,format:'avalon-16',design:DEFAULT.design};
 if(!w||!['avalon-16','avalon-17'].includes(w.format)||!Array.isArray(w.maps)||w.maps.length!==100)throw Error('Cần đủ 100 bản đồ.');
 for(let [k,v] of Object.entries(ALLOWED)){
  let row=w.design?.[k];
  if(!row||Object.keys(row).length!==Object.keys(v).length||Object.entries(v).some(([f,a])=>!a.includes(row[f])))throw Error('Sai thiết kế '+k)
 }
 for(let [k,v] of Object.entries(LEGACY)){
  let row=w.plan?.[k];
  if(!row||Object.keys(row).length!==Object.keys(v).length||Object.entries(v).some(([f,a])=>!a.includes(row[f])))throw Error('Sai hồ sơ '+k)
 }
 const t=w.plan.S01;
 w.maps.forEach((m,i)=>{
  let c=Math.floor(i/10)+1,b=m.boss;
  if(m.id!==i+1||m.chapter!==c||m.beat!==i%10+1||m.seed!==((i+1)*7919+1501)%104729||m.hp!==Math.floor(+t.hp+i*(+t.step))||!Number.isFinite(m.damage)||Math.abs(m.damage-(+t.hit+i*.21))>.001||m.speed!==42+i*.35||!Array.isArray(m.units)||m.units.length!==(w.format==='avalon-17'?MOB_COUNT:12)||!!b!==(i%10===9))throw Error('Thông số bản đồ '+(i+1)+' không hợp lệ.');
  if(b&&(b.id!==c||b.hp!==+t.boss+190*(c-1)+14*(c-1)**2||b.damage!==12+3*c||b.phases!==(c>=6?3:2)||b.respawn!==false||b.endsChapter!==true))throw Error('Sai trùm '+c);
  m.units.forEach((u,j)=>{if(u.id!==m.units.length*i+j||(w.format==='avalon-17'&&u.variant!==formationRole(j))||u.kind!==(j*5+(i+1)*7+c)%12||u.rank!==c||u.respawnMs!==300000)throw Error('Sai mốc hồi sinh hoặc vị trí.')})
 });
 return {...w,format:'avalon-17',maps:w.maps.map(expandMap)};
}
function fresh(difficulty='normal'){
 if(!MODES.includes(difficulty))throw Error('Độ khó không hợp lệ');
 return {edition:17,difficulty,kit:newKit(),at:1,open:1,history:{},answers:[],gifts:[0,0,0],ending:'',deaths:0}
}
function record(s,k){return s.history[k]??={first:0,xp:0,bonus:[],drops:[],taken:0,seen:Array(MOB_COUNT).fill(false),dead:Array(MOB_COUNT).fill(null),won:false}}
function count(n){return n}
function checkSave(s,world=DEFAULT){
 const valid=(x,l,h)=>Number.isSafeInteger(x)&&x>=l&&x<=h;
 if(!s||s.edition!==17||!MODES.includes(s.difficulty)||Array.isArray(s.history)||!valid(s.open,1,100)||!valid(s.at,1,s.open)||!valid(s.deaths,0,1e9)||!s.history||typeof s.history!=='object'||!Array.isArray(s.answers)||s.answers.length>10||s.answers.some(v=>![0,1].includes(v))||!Array.isArray(s.gifts)||s.gifts.length!==3||s.gifts.some(v=>!valid(v,0,10))||!['','dawn','throne','bells'].includes(s.ending))return false;
 if(s.gifts.reduce((a,b)=>a+b)!==s.answers.length||s.answers.length!==Math.floor((s.open-1)/10)+(s.ending?1:0))return false;
 if(s.ending&&(s.open!==100||!s.history[100]?.won||!ends(s).includes(s.ending)))return false;
 if(Object.keys(s.history).length!==s.open)return false;
 for(let k=1;k<=s.open;k++){
  let r=s.history[k];
  if(!r||typeof r.won!=='boolean'||!valid(r.first,0,MOB_COUNT)||r.won&&r.first!==MOB_COUNT||k<s.open&&!r.won||!Array.isArray(r.dead)||r.dead.length!==MOB_COUNT||!Array.isArray(r.seen)||r.seen.length!==MOB_COUNT)return false;
  let seals=0;
  for(let i=0;i<MOB_COUNT;i++){
   let t=r.dead[i];
   if(typeof r.seen[i]!=='boolean'||(t!==null&&(!r.seen[i]||!valid(t,0,8640000000000000))))return false;
   if(r.seen[i])seals++
  }
  if(seals!==r.first||k%10!==0&&r.first===MOB_COUNT&&!r.won)return false
 }
 return validKit(s,valid,world)
}
function ends(s){let light=s.answers.reduce((n,x)=>n+(x===0),0);return ['dawn','throne',...(light>=4&&light<=6?['bells']:[])]}
function seedRand(n){return ()=>{n=(Math.imul(n,1664525)+1013904223)>>>0;return n/4294967296}}
function stamp(s){return JSON.stringify(s)}
function enter(world,s,id,now){
 if(!Number.isInteger(id)||id<1||id>s.open||s.ending||!MODES.includes(s.difficulty))throw Error('Khóa đường');
 s.at=id;
 let rec=record(s,id),def=expandMap(world.maps[id-1]),rand=seedRand(def.seed),conf=world.plan;
 let h=conf.G01,mode=MODES.indexOf(s.difficulty),pressure=difficultyScale(mode)/100;
 const tuning=TEAM17.G01||{},scout=TEAM17.S01||{},speed=Number(tuning.baseSpeed||325);
 const hero={x:FIELD_W/2,y:FIELD_H/2,r:17,aim:0,face:1,...levelStats(s,h),speed,ward:Math.min(.42,s.gifts[1]*.045),pot:2,waveMax:(+h.wave)*(.97**s.gifts[2]),wave:0,roll:0,ifr:0,cut:0,slow:0,dash:0,anim:0};
 hero.hp=hero.max;
 const e={world,s,rec,def,hero,mon:[],shot:[],zones:[],fx:[],blocks:[],now,age:0,mode:rec.won&&s.open===id?'reward':'play',boss:null,conf,last:'',random:rand,
  bounds:{w:FIELD_W,h:FIELD_H},pressure,aggro:Number(tuning.aggro||325)+22*(mode-1)+def.chapter*3,cap:Number(tuning.cap||10)+mode-1,
  heal:Number(tuning.heal||2)/100,healEvery:[1,3,7][mode],modeIndex:mode,engaged:[],pace:scout.pace||'steady'};
 const spin=rand()*TAU;
 // Markers delimit the districts. Keep the opening and spawn anchors clear.
 for(let i=0;i<18+id%5;i++){
  const q={x:170+rand()*(FIELD_W-340),y:130+rand()*(FIELD_H-260),r:23+rand()*8};
  if(dist(q,hero)>238&&e.blocks.every(a=>dist(a,q)>143))e.blocks.push(q)
 }
 const hpScale=difficultyHP(s.difficulty);
 // A seeded shuffle avoids repeating the same family in every column while
 // preserving each actor’s anchor across travel, save/reload and revival.
 const cells=Array.from({length:MOB_COUNT},(_,j)=>j);
 for(let j=cells.length-1;j>0;j--){
  const n=Math.floor(rand()*(j+1));[cells[n],cells[j]]=[cells[j],cells[n]]
 }
 for(let i=0;i<MOB_COUNT;i++){
  let u=def.units[i],stat=TYPES[u.kind],v=u.variant,cell=cells[i];
  const row=Math.floor(cell/12),col=cell%12,arc=col/11*Math.PI;
  let x=(col+.5)*FIELD_W/12,y=(row+.5)*FIELD_H/11;
  if(scout.spawn==='stagger')x+=(row%2?-1:1)*55;
  else if(scout.spawn==='arc')y+=Math.sin(arc*2+row*.77)*48;
  else {x+=Math.cos(row*1.7+spin)*48;y+=Math.sin(col*1.7+spin)*32}
  x+=rand()*53-26;y+=rand()*35-17;
  const p={x,y};
  if(dist(hero,p)<174){
   let a=Math.atan2(p.y-hero.y,p.x-hero.x);
   p.x=hero.x+179*Math.cos(a);p.y=hero.y+179*Math.sin(a)
  }
  for(let rock of e.blocks)if(dist(rock,p)<rock.r+47){
   let a=Math.atan2(p.y-rock.y,p.x-rock.x);
   p.x=rock.x+Math.cos(a)*(rock.r+48);p.y=rock.y+Math.sin(a)*(rock.r+48)
  }
  x=clamp(p.x,75,FIELD_W-75);y=clamp(p.y,73,FIELD_H-73);
  let a=rand()*TAU,info=mobInfo(u.kind,v);
  const strength=(.85+v*.025)*(v===10?1.16:1),pace=(e.pace==='swift'?1.1:1)*(v===7?1.23:1)*(1+.07*(mode-1));
  let m={...info,i,id:u.id,kind:u.kind,variant:v,boss:false,x,y,r:stat[4],max:Math.ceil(stat[2]*def.hp*hpScale*strength),
   speed:stat[3]*def.speed*pace*1.35,hit:def.damage*pressure*(.90+v*.022),
   sx:x,sy:y,deadAt:rec.dead[i],aim:a,wind:0,cool:250+rand()*870,seq:0,flash:0,stun:0,dash:0,anim:rand()*5,
   state:'patrol',alert:0,patrolAngle:a,patrolRadius:34+rand()*34,patrolSpin:(rand()<.5?-1:1)*(.52+rand()*.57)};
  m.hp=m.deadAt===null?m.max:0;m.returning=!!rec.seen[i];e.mon.push(m)
 }
 if(def.boss&&rec.first===MOB_COUNT&&!rec.won)arrive(e);
 else revive(e,now);
 return e
}
function revive(e,now){
 if(e.boss||(e.def.boss&&e.rec.first===MOB_COUNT&&!e.rec.won))return;
 for(const m of e.mon)if(m.hp<=0&&reborn(m,now)){
  Object.assign(m,{x:m.sx,y:m.sy,hp:m.max,deadAt:null,deathAge:undefined,hurtAt:undefined,cool:1300,dash:0,stun:0,wind:0,flash:0,seq:0,lift:0,alert:0,state:'patrol',struck:undefined,crowned:false,guard:false,flankUntil:0,hasteUntil:0});
  m.returning=true;e.rec.dead[m.i]=null;e.dirty=true;event(e,m,'rise',32,'Hồi sinh')
 }
}
function arrive(e){
 if(e.boss||e.rec.won||!e.def.boss||e.rec.first!==MOB_COUNT)return;
 // A sealed boss arena excludes every ordinary actor, including earlier revivals.
 e.bounds={w:W,h:H};e.blocks=[];e.shot=[];e.zones=[];e.fx=[];e.engaged=[];
 for(const u of e.mon){
  u.sx=u.x=clamp(u.sx/3,65,W-65);u.sy=u.y=clamp(u.sy/3,65,H-65);
  u.wind=u.stun=u.dash=u.alert=u.lift=0;u.hp=0;u.cast=null;u.deathAge=undefined
 }
 Object.assign(e.hero,{x:324,y:H/2,face:1,aim:0,ifr:1100,wave:0,dash:0,slow:0,pending:false,hp:e.hero.max,pot:2});
 const d=e.def.boss,hp=bossHP(e.world,d,e.s.difficulty);
 const m={i:MOB_COUNT,id:d.id,kind:11+d.id,boss:true,x:W-240,y:H/2,r:37,casts:0,moves:0,trail:[],max:hp,hp,hit:d.damage*e.pressure,speed:55+4*d.id,wind:0,cool:480,seq:0,stun:0,dash:0,flash:0,aim:Math.PI,anim:0,stage:1};
 e.boss=m;e.mon.push(m);e.last=BOSSES[d.id-1]+' xuất hiện';event(e,m,'ring',105);e.signal='boss'
}
function event(e,p,type,r,msg='',angle=0){
 e.fx.push({x:p.x,y:p.y,type,r,msg,angle,ttl:msg?690:340,life:msg?690:340})
}
function advance(e,answer,gift,ending,now){
 let s=e.s,k=s.at;if(e.mode!=='reward'||!e.rec.won||k!==s.open||s.ending)throw Error('Chưa đủ điều kiện');
 if(k%10===0){
  if(![0,1].includes(answer)||![0,1,2].includes(gift))throw Error('Thiếu lựa chọn');
  if(k===100&&!ends({answers:s.answers.concat(answer)}).includes(ending))throw Error('Kết thúc chưa mở');
  s.answers.push(answer);s.gifts[gift]++;
  if(k===100){s.ending=ending;e.mode='end';return e}
 }
 s.open++;return enter(e.world,s,s.open,now)
}
function move(e,p,dx,dy,ghost=false){
 let ox=p.x,oy=p.y;
 p.x+=dx;p.y+=dy;
 if(!ghost)for(let rock of e.blocks){
  let min=p.r+rock.r;
  if(Math.abs(p.x-rock.x)>=min||Math.abs(p.y-rock.y)>=min)continue;
  let d=dist(p,rock);
  if(d<min){
   let a=Math.atan2(p.y-rock.y,p.x-rock.x);let slide=((p.i||0)%2?1:-1);
   if(p!==e.hero&&Math.abs(dx*Math.sin(a)-dy*Math.cos(a))<.38*Math.hypot(dx,dy))a+=slide*Math.hypot(dx,dy)/min;
   p.x=rock.x+min*Math.cos(a);p.y=rock.y+min*Math.sin(a)
  }
 }
 p.x=clamp(p.x,34+p.r,e.bounds.w-34-p.r);p.y=clamp(p.y,28+p.r,e.bounds.h-28-p.r);
 let step=Math.hypot(p.x-ox,p.y-oy);p.anim+=step/12;
 p.travel=(p.travel||0)+step;p.walk=step>0?e.age:p.walk
}
function harm(e,m,n,now,heavy=false){
 if(m.hp<=0||e.mode!=='play')return;
 if(m.boss&&m.id>=8){
  if(heavy){
   if(m.plated)event(e,m,'ring',55,'Vỡ giáp');
   m.plated=false;m.chain=0;
  }else{
   m.chain=(m.chain||0)+1;
   if(m.chain>10-(m.id-8)*2&&!m.plated){m.plated=true;e.last='Dùng Sóng chuông ở gần để phá giáp'}
   if(m.plated)n*=.36-(m.id-8)*.07;
  }
 }
 if(!heavy&&m.kind===1&&e.conf.G02.warden==='shield'&&m.wind<=0&&
    (e.hero.x-m.x)*Math.cos(m.aim)+(e.hero.y-m.y)*Math.sin(m.aim)>0)n*=.62;
 if(!m.boss){
  if(!heavy&&m.variant===1)n*=.8;
  if(m.guard){if(!heavy)n*=.48;m.guard=false}
  m.alert=e.age+2400
 }
 m.hurtAt=e.age;n=Math.max(1,Math.round(n));m.hp=Math.max(0,m.hp-n);m.flash=115;
 event(e,m,'hit',m.r,String(n));
 if(!m.hp){
  m.wind=0;m.dash=0;m.lift=0;m.cast=null;m.deadAt=now;m.deathAge=e.age;
  if(!m.boss){
   e.rec.dead[m.i]=now;
   if(m.variant===3)zone(e,m,68,m.hit,760);
   if(!e.rec.seen[m.i]){
    e.rec.seen[m.i]=true;e.rec.first++;drop(e,m);
    if(e.rec.first%e.healEvery===0)e.hero.hp=Math.min(e.hero.max,e.hero.hp+Math.ceil(e.hero.max*e.heal))
   }
   if(e.rec.first===MOB_COUNT&&e.def.boss&&!e.rec.won)arrive(e)
  }
  if((m.boss||e.rec.first===MOB_COUNT&&!e.def.boss)&&!e.rec.won){
   e.rec.won=true;if(m.boss)refreshLevel(e);e.mode='reward';e.shot=[];e.zones=[];e.signal='win'
  }
  e.dirty=true
 }
}
function damage(e,n,slow=false){
 const h=e.hero;if(h.ifr>0||h.hp<=0||e.mode!=='play')return false;
 n=Math.max(1,Math.round(n*(1-h.ward)*(1-kitStats(e).armor)*(e.boss?.cast&&kitStats(e).special===10?.82:1)));h.hp=Math.max(0,h.hp-n);h.ifr=e.modeIndex===2?360:460;h.hurtAt=e.age;e.signal='hurt';if(slow)h.slow=kitStats(e).special===4?450:1350;
 event(e,h,'ouch',23,'−'+n);
 if(!h.hp){e.s.deaths++;e.mode='dead';e.dirty=true}
 return true
}
function player(e,dt,key){
 const h=e.hero,sec=dt/1000,stats=kitStats(e);
 for(let k of ['cut','roll','wave','ifr','dash','slow'])h[k]=Math.max(0,h[k]-dt);
 let x=key.x||0,y=key.y||0,len=Math.hypot(x,y);
 if(len>1){x/=len;y/=len}
 if(key.roll&&h.roll<=0){h.dash=165;h.roll=1440-stats.dodge*2-(stats.special===8?240:0);h.ifr=360+stats.dodge+(stats.special===1?100:0);h.evadeAt=e.age;h.dir=len>.01?Math.atan2(y,x):h.aim;event(e,h,'dash',46)}
 if(h.dash>0)move(e,h,sec*805*Math.cos(h.dir),sec*805*Math.sin(h.dir));
 else if(len>.01)move(e,h,sec*x*h.speed*(h.slow?.62:1),sec*y*h.speed*(h.slow?.62:1));
 // Archers on hard difficulty can lead a consistent run, never a roll.
 h.vx=h.dash?0:x*h.speed*(h.slow?.62:1);h.vy=h.dash?0:y*h.speed*(h.slow?.62:1);
 if(x&&e.age-(h.swingAt??-999)>170)h.face=Math.sign(x);
 if(key.flask&&h.pot&&h.hp<h.max){let n=Math.min(h.max-h.hp,+e.conf.G01.flask+Math.round(stats.heal)+(stats.special===5?25:0)+h.potionBonus);h.hp+=n;h.pot--;h.healAt=e.age;event(e,h,'heal',25,'+'+n);e.signal='heal'}
 let nearest=null,d=1e6;
 for(let m of e.mon)if(m.hp>0&&dist(h,m)<d){nearest=m;d=dist(h,m)}
 if(nearest&&d<185)h.aim=Math.atan2(nearest.y-h.y,nearest.x-h.x);
 else if(len>.01)h.aim=Math.atan2(y,x);
 if(key.wave&&h.wave<=0){
  h.chimeAt=e.age;h.wave=h.waveMax*(e.boss?1:.68)*(stats.link?.88:1)*(stats.special===6?.78:1);event(e,h,'wave',e.boss?207:239);e.signal='wave';
  e.shot=e.shot.filter(p=>dist(h,p)>(stats.special===2?360:212));
  for(const m of [...e.mon])if(m.hp&&dist(h,m)<(e.boss?201:233)+m.r){harm(e,m,h.atk*(m.boss?1:1.28)*(stats.special===7?1.23:1)*(1.85+e.s.gifts[2]*.1)*stats.wave*(stats.link?1.15:1),e.now,true);if(!m.boss)m.stun=440}
 }
 if(h.cut<=0&&(key.attack||key.auto&&nearest&&d<(e.boss?99:121)+nearest.r)){
  h.cut=e.boss?355:295;h.face=Math.sign(Math.cos(h.aim))||1;
  h.swingAt=e.age;h.swingAim=h.aim;h.pending=true
 }
 if(h.pending&&e.age-h.swingAt>=90){
  h.pending=false;event(e,h,'slash',e.boss?108:138,'',h.swingAim);e.signal='cut';
  for(let m of [...e.mon])if(m.hp&&dist(m,h)<(m.boss?106:135)+m.r&&(dist(h,m)<51||Math.cos(Math.atan2(m.y-h.y,m.x-h.x)-h.swingAim)>-.22))harm(e,m,h.atk*stats.blade*(m.boss?1:1.14)*(stats.special===3&&m.boss?1.17:1),e.now)
 }
}

function volley(e,m,num,spread=TAU,offset=0,scale=1){
 const full=spread===TAU;let sp=(146+e.def.chapter*8+(m.boss?24:0))*scale;
 for(let i=0;i<num;i++){
  let a=m.aim+offset+(full?TAU*i/num:(i-(num-1)/2)*spread/Math.max(1,num-1));
  e.shot.push({x:m.x,y:m.y,dx:Math.cos(a)*sp,dy:Math.sin(a)*sp,r:m.boss?10:7,t:4100,n:m.hit*(m.boss?.83:.92),slow:m.kind===11||m.kind===7,big:m.boss,owner:m.boss?null:m})
 }
}
function zone(e,p,r,n,t,slow=false){e.zones.push({x:p.x,y:p.y,r,n,t,max:t,slow})}
const aspects=['','charge','fan','quake','venom','fire','blink','hammer','crow','dragon','king'];
function chooseSkill(e,m){
 if(m.boss){
  let mods=e.conf.S02,second=['','fan',mods.two,'cross',mods.four,'ring',mods.six,'quake',mods.eight,'charge',mods.ten];
  return m.seq%3===1?second[m.id]:m.seq%3===2&&m.id>2?'charge':aspects[m.id]
 }
 return m.ids[m.seq%3]
}
function preparePack(e){
 let h=e.hero,list=e.engaged;
 list.length=0;
 for(let m of e.mon){
  if(m.boss||m.hp<=0)continue;
  m.alert=Math.max(0,m.alert||0);
  const reach=e.aggro+(m.ranged?68:0)+(m.variant===7?52:0)+(m.alert>e.age?185:0);
  let x=h.x-m.x,y=h.y-m.y;
  m.engaged=false;
  if(x*x+y*y<reach*reach||m.wind>0||m.dash>0){
   m.distance2=x*x+y*y;
   list.push(m)
  }
 }
 // Reserve slots for telegraphed attacks before recruiting nearby allies.
 // A quick roll through two packs must not trigger two full volleys at once.
 if(list.length>e.cap){
  list.sort((a,b)=>+(b.wind>0||b.dash>0)-+(a.wind>0||a.dash>0)||a.distance2-b.distance2||a.i-b.i);
  list.length=e.cap
 }
 for(const m of list){m.engaged=true;m.alert=e.age+1550}
}
function patrol(e,m,dt){
 // Distant enemies still travel in real world space, with an individual orbit.
 // They return to their initial patrol when they lose sight of the player.
 const a=m.patrolAngle+e.age*.001*m.patrolSpin;
 const dx=m.sx+Math.cos(a)*m.patrolRadius-m.x,dy=m.sy+Math.sin(a)*m.patrolRadius*.74-m.y;
 const d2=dx*dx+dy*dy;
 if(d2<.0001)return;
 const step=Math.min(1,m.speed*(d2>14000?.8:.57)*dt*.001/Math.sqrt(d2));
 m.state=d2>14000?'return':'patrol';
 m.aim=Math.atan2(dy,dx);
 m.cool=Math.max(0,m.cool-dt);
 const air=[3,5,8,10].includes(m.kind);
 move(e,m,dx*step,dy*step,air)
}
function mobMove(e,m,dt){
 if(!m.engaged){patrol(e,m,dt);return}
 let h=e.hero,dx=h.x-m.x,dy=h.y-m.y,d=Math.sqrt(dx*dx+dy*dy),a=Math.atan2(dy,dx);
 const side=m.i%2?-1:1,skill=chooseSkill(e,m),sec=dt*.001;
 const range=m.ranged?390:['leap','rush','charge','blink','swoop','feather','shade','trample'].includes(skill)?246:
  ['sonic','lance','talons','chill','howl','bulwark','hunger','scythe'].includes(skill)?151:70;
 m.state='chase';m.aim=a;m.cool-=dt;
 if((m.variant===10||m.returning)&&!m.crowned){
  m.crowned=true;
  if(TEAM17.S02?.born==='shield'){m.guard=true;event(e,m,'ring',32,'Hộ giáp')}
  else {
   let n=0;
   for(let ally of e.mon)if(ally!==m&&!ally.boss&&ally.hp>0&&dist(ally,m)<310){
    ally.flankUntil=e.age+2900;ally.alert=e.age+2900;if(++n===2)break
   }
  }
 }
 if(m.cool<=0&&d<=range){
  const lead=m.ranged&&e.modeIndex===2?.22+.012*e.def.chapter:0;
  m.target={x:clamp(h.x+lead*(h.vx||0),0,e.bounds.w),y:clamp(h.y+lead*(h.vy||0),0,e.bounds.h)};
  if(lead)m.aim=Math.atan2(m.target.y-m.y,m.target.x-m.x);
  m.skill=skill;
  m.wind=m.delay=Math.max(275,(m.ranged?620:535)-15*e.def.chapter-(e.modeIndex===2?66:e.modeIndex===0?-28:0));
  m.state='wind';return
 }
 let v=m.speed*(m.hasteUntil>e.age?1.24:1);
 if(e.pace==='surge')v*=1+.27*Math.sin(e.age*.004+m.patrolAngle);
 if(m.ranged&&d<217){
  a+=d<137?Math.PI:side*Math.PI/2;v*=.7;m.state='kite'
 }else if(d<40)v=0;
 else if((m.variant===4||m.flankUntil>e.age||m.kind===5||m.kind===8)&&d>86)a+=side*.65;
 let vx=v*Math.cos(a),vy=v*Math.sin(a);
 for(let other of e.engaged){
  if(other===m||!other.hp)continue;
  let x=m.x-other.x,y=m.y-other.y,min=m.r+other.r+6;
  if(x*x+y*y>=min*min)continue;
  let gap=Math.sqrt(x*x+y*y)||1,k=4*(min-gap)/gap;
  vx+=x*k;vy+=y*k
 }
 move(e,m,vx*sec,vy*sec,[3,5,8,10].includes(m.kind))
}
function mobAttack(e,m){
 let skill=m.skill,h=e.hero,n=m.hit,d=dist(h,m),p=m.target;
 let a=m.aim,point=(q,r,b=a)=>({x:q.x+Math.cos(b)*r,y:q.y+Math.sin(b)*r});
 const hit=(amount=n,slow=false)=>strike(e,m,amount,slow);
 const front=Math.cos(Math.atan2(h.y-m.y,h.x-m.x)-a)>-.15||d<m.r+h.r;
 const ring=(q,r,delay,slow=false,factor=1)=>{zone(e,q,r,n*factor,delay,slow);e.zones.at(-1).owner=m};
 m.struck=e.age;m.state='recover';
 switch(skill){
  case 'howl':
   for(let q of e.engaged)if(q.hp&&dist(q,m)<240){q.hasteUntil=e.age+2900;q.cool*=.55}
   ring(m,142,430,true,.52);break;
  case 'bulwark':
   for(let q of e.engaged)if(q.hp&&dist(q,m)<162){q.guard=true;event(e,q,'ring',38)}
   if(d<88&&front)hit();break;
  case 'rain':
   for(let i=-1;i<=1;i++)ring(point(p,76*i,a+1.17),51,710+i*160);break;
  case 'shade':
   ring(m,69,600,true);move(e,m,p.x-m.x+Math.sin(a)*81,p.y-m.y-Math.cos(a)*81,true);ring(m,93,510,true);break;
  case 'wisp':
   volley(e,m,3,.35,0,.83);
   for(let v of e.shot.slice(-3)){v.siphon=true;v.slow=true}
   break;
  case 'scythe':
   if(d<131&&front)hit(n*1.12);
   for(let i of [-1,1])ring(point(m,90,a+i*.66),57,480);break;
  case 'geyser':
   for(let i=0;i<3;i++)ring(point(p,53*i),47+13*i,450+316*i,true,.76);break;
  case 'hunger':
   if(d<166&&front&&hit(n*.93))m.hp=Math.min(m.max,m.hp+Math.ceil(m.max*.37));
   ring(p,62,535);break;
  case 'flare':
   volley(e,m,8,TAU,0,1.17);ring(m,110,485);break;
  case 'cocoon':
   for(let i=0;i<4;i++)ring(point(p,94,a+i*TAU/4),54,595,true,.71);
   ring(p,64,910,true);break;
  case 'trample':case 'feather':case 'leap':case 'charge':case 'rush':case 'swoop':
   if(skill==='feather')volley(e,m,4,1.45);
   if(skill==='trample')for(let i=0;i<3;i++)ring(point(m,85*i),48,460+130*i,true,.62);
   m.dash=m.dashSpan=skill==='charge'?395:skill==='swoop'||skill==='feather'?335:skill==='trample'?428:290;m.touched=false;m.state='dash';break;
  case 'rend':if(d<85&&front)hit(n*1.32);break;
  case 'shield':if(d<85&&front)hit();m.guard=true;break;
  case 'bash':if(d<89&&front&&hit(n*1.07))move(e,h,Math.cos(a)*44,Math.sin(a)*44);break;
  case 'twice':if(d<85&&front)hit();ring(m,84,508);break;
  case 'drain':if(d<89&&front&&hit(n*1.08))m.hp=Math.min(m.max,m.hp+Math.ceil(m.max*.24));break;
  case 'cleave':if(d<100&&Math.cos(Math.atan2(h.y-m.y,h.x-m.x)-a)>-.15)hit(n*1.48);ring(point(m,66),61,540);break;
  case 'lance':if(d<161&&Math.cos(Math.atan2(h.y-m.y,h.x-m.x)-a)>.89)hit(n*1.42);break;
  case 'talons':for(let s of [-1,1])ring(point(p,s*35,a+Math.PI/2),48,s<0?260:475);break;
  case 'sonic':if(d<165)hit(n*.83,true);ring(m,118,520,true);break;
  case 'chill':ring(p,101,330,true);break;
  case 'blink':move(e,m,p.x+Math.cos(a)*49-m.x,p.y+Math.sin(a)*49-m.y,true);ring(m,80,465);break;
  case 'double':volley(e,m,2,.18);break;
  case 'fan':volley(e,m,4,.63);break;
  case 'kite':volley(e,m,1,.1);move(e,m,-36*Math.cos(a),-36*Math.sin(a));break;
  case 'pierce':volley(e,m,1,.1,0,1.63);e.shot.at(-1).n*=1.32;break;
  case 'mend':
   for(let q of e.mon)if(q!==m&&q.hp&&!q.boss&&dist(q,m)<200){
    let n=Math.min(q.max-q.hp,Math.ceil(q.max*.12));
    if(n>0){q.hp+=n;event(e,q,'heal',20,'+'+n)}
   }
   volley(e,m,1,.12);break;
  case 'curse':ring(p,87,540);ring(point(p,70),54,840);break;
  case 'thorns':for(let s of [-1,0,1])ring(point(p,s*74,a+1.571),42,500+s*130);break;
  case 'venom':ring(p,75,590,true);ring(p,57,1260,true,.72);break;
  case 'spit':volley(e,m,3,.46);break;
  case 'mire':ring(p,108,775,true,.8);break;
  case 'fire':volley(e,m,7);break;
  case 'spiral':volley(e,m,4);volley(e,m,4,TAU,.62,.63);break;
  case 'ember':ring(p,58,470);volley(e,m,2,.37);break;
  case 'web':ring(p,70,590,true);if(TEAM17.S02?.web==='poison')ring(p,46,1200,false,.6);break;
  case 'snare':ring(point(p,70),76,425,true);ring(p,61,780,true);break
 }
 if(m.variant===8)ring(p,47,890,true,.61);
 if(m.variant===9&&m.seq%2===1)ring(p,68,620,false,1.27);
 m.seq++;m.cool=(1820-e.def.chapter*36+e.random()*480)*(m.variant===5?.66:1)*(e.modeIndex===2?.82:e.modeIndex===0?1.08:1);
 event(e,m,'pulse',m.r+23)
}
function strike(e,m,n,slow){
 if(!damage(e,n,slow||m?.variant===2))return false;
 if(m?.variant===6&&m.hp>0)m.hp=Math.min(m.max,m.hp+Math.ceil(m.max*.14));
 return true
}
function execute(e,m){
 if(!m.boss)return mobAttack(e,m);
 m.struck=e.age;m.moves++;
 let a=m.skill,h=e.hero,n=m.hit,stage=m.stage;
 if(a==='charge'){m.dash=395;m.touched=false}
 else if(a==='drain'){
  if(dist(h,m)<179&&damage(e,n))m.hp=Math.min(m.max,m.hp+Math.floor(m.max*.05));
  volley(e,m,10)
 }else if(a==='mend'){
  for(let u of e.mon)if(u.hp&&dist(m,u)<235&&!u.boss)u.hp=Math.min(u.max,u.hp+Math.ceil(u.max*.11));
  volley(e,m,1,.25)
 }else if(a==='blink'){
  move(e,m,h.x+Math.cos(m.aim)*66-m.x,h.y+Math.sin(m.aim)*66-m.y,true);zone(e,m,91,n,590);volley(e,m,6+stage*2)
 }else if(a==='venom'||a==='quake'){
  zone(e,m.target,110,n,620,a==='venom');
  for(let i=0;i<stage+2;i++){let ang=TAU*i/(stage+2);zone(e,{x:h.x+145*Math.cos(ang),y:h.y+145*Math.sin(ang)},78,n,810,true)}
 }else if(a==='hammer'||a==='king'){
  zone(e,m,149,n,520);volley(e,m,8+stage*2);zone(e,m.target,92,n,690)
 }else if(a==='spiral'||a==='crow'){
  volley(e,m,7,TAU,0,.82);volley(e,m,7,TAU,.33,1.24)
 }else if(a==='dragon')volley(e,m,6+stage,1.7,0,1.3);
 else if(a==='fan')volley(e,m,3+stage,.94);
 else if(a==='cross'){volley(e,m,4);volley(e,m,4,TAU,.785,.68)}
 else volley(e,m,8+stage*2);
 if(stage>=2)zone(e,h,65,n,880);
 if(stage>=3)volley(e,m,6,TAU,.25,.88);
 event(e,m,'pulse',m.r+32);
 m.seq++;m.cool=Math.max(350,1270-m.id*58-stage*95)
}
function enemy(e,m,dt){
 if(m.hp<=0)return;
 let h=e.hero,sec=dt/1000;
 m.flash=Math.max(0,m.flash-dt);const stunned=m.stun>0;m.stun=Math.max(0,m.stun-dt);
 if(stunned){if(m.lift>0)m.lift=Math.max(0,m.lift-dt*.18);m.dash=0;m.wind=0;m.cast=null;m.struck=e.age;return}
 if(!m.dash&&!m.cast&&m.lift>0)m.lift=Math.max(0,m.lift-dt*.18);
 if(m.boss){
  const t=phase(m.hp,m.max,m.id);
  if(!m.trail.length||e.age-m.trail.at(-1).time>=48){
   m.trail.push({x:m.x,y:m.y,lift:m.lift||0,time:e.age});if(m.trail.length>+e.world.design.G06.echo)m.trail.shift()
  }
  if(t>m.stage){m.moves=99;m.stage=t;m.cool=0;event(e,m,'ring',133,'Giai đoạn '+t);volley(e,m,4+t)}
  if(casting(e,m,dt))return;
  if(m.wind<=0&&m.dash<=0&&(!m.casts||m.moves>=cadence(m.stage,m.id))&&m.cool<=dt){special(e,m);casting(e,m,dt);return}
 }
 if(m.dash>0){
  m.dash=Math.max(0,m.dash-dt);
  if(!m.boss&&(m.skill==='leap'||m.skill==='swoop'||m.skill==='feather'))m.lift=Math.sin(Math.PI*m.dash/m.dashSpan)*(m.skill==='leap'?26:44);
  const air=m.boss||[3,5,8,10].includes(m.kind);
  move(e,m,660*sec*Math.cos(m.aim),660*sec*Math.sin(m.aim),air);
  if(!m.touched&&dist(h,m)<m.r+h.r&&(m.lift||0)<28){m.touched=true;strike(e,m,m.hit*1.25)}
  if(!m.dash){m.lift=0;m.struck=e.age;m.state='recover'}
  return
 }
 if(m.wind>0){m.wind=Math.max(0,m.wind-dt);if(!m.wind)execute(e,m);return}
 if(!m.boss)return mobMove(e,m,dt);
 let d=dist(h,m),ang=Math.atan2(h.y-m.y,h.x-m.x);
 m.cool-=dt;m.aim=ang;
 const skill=chooseSkill(e,m);
 if(m.cool<=0&&d<=585){
  m.target={x:h.x,y:h.y};m.skill=skill;m.wind=m.delay=Math.max(395,850-m.id*26-m.stage*48);return
 }
 let a=ang,v=m.speed*(1+.08*(m.stage-1));
 if(d<m.r+24)v=0;
 if(d<170){a+=Math.PI*.57;v*=.8}
 if(d>165)a+=.25*Math.sin(e.age/470+m.id);
 let dx=v*Math.cos(a),dy=v*Math.sin(a);
 for(let o of e.mon)if(o!==m&&o.hp>0){
  let gap=dist(m,o)||1,over=m.r+o.r+6-gap;
  if(over>0){dx+=over*(m.x-o.x)*3/gap;dy+=over*(m.y-o.y)*3/gap}
 }
 move(e,m,dx*sec,dy*sec,true);
}
function tick(e,ms,key={},now=Date.now()){
 if(e.mode!=='play')return;
 const dt=clamp(ms,0,50);const before=e.age;e.age+=dt;e.now=now;
 const chapter=e.def.chapter,period=5600-270*chapter;
 if(chapter>=2&&Math.floor(before/period)<Math.floor(e.age/period)){
  zone(e,e.hero,58+chapter*2,e.def.damage*1.3*e.pressure,1030-chapter*26,chapter>=7);
  if(chapter>=5)zone(e,{x:e.bounds.w-e.hero.x,y:e.bounds.h-e.hero.y},93,e.def.damage*e.pressure,770);
 }
 revive(e,now);e.fx=e.fx.filter(z=>(z.ttl-=dt)>0);
 player(e,dt,key);grab(e);if(e.mode!=='play')return;
 preparePack(e);
 for(let m of e.mon)enemy(e,m,dt);
 // Smooth acceleration at toe-off, slow the gait on landing. Never cycle a run
 // while the boss is on a scripted flight path or the hero is dodging.
 for(let m of [e.hero,...e.mon]){
  let moving=m.walk===e.age&&!m.cast&&!(m.dash>0);
  m.strideWeight=clamp((m.strideWeight||0)+(moving?dt/145:-dt/175),0,1);
  let step=(m.travel||0)-(m.lastTravel||0);
  if(moving)m.footPhase=(m.footPhase||0)+Math.min(step,dt*.255);
  m.lastTravel=m.travel||0
 }
 e.shot=e.shot.filter(p=>{
  p.x+=p.dx*dt/1000;p.y+=p.dy*dt/1000;p.t-=dt;
  if(p.t<=0||p.x<0||p.x>e.bounds.w||p.y<0||p.y>e.bounds.h)return false;
  if(dist(p,e.hero)<p.r+e.hero.r){
   if(strike(e,p.owner,p.n*(kitStats(e).special===9?.75:1),p.slow)&&p.siphon&&p.owner?.hp){
    p.owner.hp=Math.min(p.owner.max,p.owner.hp+Math.ceil(p.owner.max*.22));event(e,p.owner,'heal',22)
   }
   return false
  }
  return true
 });
 e.zones=e.zones.filter(z=>{z.t-=dt;if(z.t>0)return true;
  if(inside(z,e.hero))strike(e,z.owner,z.n,z.slow);event(e,z,'pulse',z.r);if(z.royal)impact(e,z);return false});
 if(e.fx.length>130)e.fx=e.fx.slice(-130);
}



// These strings are translated only at the presentation boundary. The same
// actors, timestamps and attack IDs survive switching language during a fight.
if(typeof register17==='function')register17({
 'Lang xám':'Gray Wolf',
 'Lao thẳng khi thấy con mồi.':'Charges straight at its prey.',
 'Lính khiên':'Shield Guard',
 'Chịu ít sát thương từ phía trước, trừ sóng chuông.':'Blocks part of a frontal hit. Bell Wave bypasses the shield.',
 'Cung thủ gai':'Thorn Archer',
 'Giữ khoảng cách, ngắm trước khi bắn.':'Keeps its distance and takes aim before firing.',
 'Hồn lạnh':'Frost Wraith',
 'Hút máu hoặc dịch chuyển sau lưng.':'Drains health or slips behind you.',
 'Tu sĩ sương':'Mist Priest',
 'Chữa đồng đội hoặc rải vùng nguyền.':'Heals allies or curses the ground.',
 'Quạ mỏ sắt':'Ironbeak Raven',
 'Vờn quanh rồi bổ xuống.':'Circles its prey, then dives.',
 'Lính xương':'Skeleton Guard',
 'Tấn công hai nhịp liên tiếp.':'Strikes twice in quick succession.',
 'Cóc đầm lầy':'Marsh Toad',
 'Phun đầm độc, chậm nhưng nguy hiểm.':'Slow but deadly. Spits pools of poison.',
 'Dơi đỏ':'Red Bat',
 'Bám sườn và rút máu.':'Flanks you and drains your health.',
 'Kỵ sĩ lưu đày':'Exiled Knight',
 'Phi nước đại dọc đường cảnh báo.':'Gallops along the marked path.',
 'Đốm lửa ma':'Ghost Flame',
 'Bắn cầu lửa ra nhiều hướng.':'Hurls fireballs in several directions.',
 'Nhện dệt đêm':'Night Spider',
 'Giăng tơ làm chậm bước chân.':'Spins webs that slow you down.',
 'Hươu Gác Mộ':'Gravekeeper Stag',
 'Lão Lái Đò':'Old Ferryman',
 'Hiệp Sĩ Đá':'Stone Knight',
 'Mãng Xà Hồ Sâu':'Serpent of the Deep',
 'Viện Trưởng Đỏ':'Crimson Abbot',
 'Nữ Vương Sương':'Frost Queen',
 'Thợ Rèn Sấm':'Thunder Smith',
 'Kỵ Sĩ Quạ':'Raven Knight',
 'Rồng Tro':'Ash Dragon',
 'Vua Không Tên':'Nameless King',
 'Thương':'Spear',
 'Giáp':'Armor',
 'Chuông':'Bell',
 'Rừng Thẳm':'Deepwood',
 'Giữ địa bàn, di chuyển theo vòng tuần tra.':'Patrols its territory in a circle.',
 'Thiết Giáp':'Ironclad',
 'Giáp dày giảm đòn thường. Sóng chuông xuyên giáp.':'Heavy armor weakens basic attacks. Bell Wave pierces it.',
 'Băng Lam':'Blue Ice',
 'Đòn trúng khiến bước chân nặng hơn.':'Slows you with each hit.',
 'Tro Đỏ':'Red Ash',
 'Bùng lửa tại chỗ sau khi gục ngã.':'Bursts into flames on death.',
 'Dạ Tinh':'Night Star',
 'Đánh vòng sườn thay vì đuổi thẳng.':'Circles around to your flank.',
 'Hoàng Kim':'Golden',
 'Rút ngắn thời gian nghỉ giữa hai đòn.':'Recovers more quickly between attacks.',
 'Huyết Nguyệt':'Blood Moon',
 'Hút sinh lực mỗi lần gây sát thương.':'Steals health whenever it deals damage.',
 'Gió Lốc':'Whirlwind',
 'Di chuyển nhanh, truy đuổi xa hơn.':'Moves faster and pursues you farther.',
 'Độc Nha':'Venomfang',
 'Rải độc tại vị trí đang nhắm đến.':'Poisons the ground around its target.',
 'Sấm Tím':'Violet Thunder',
 'Gọi thêm một tia sét sau mỗi hai đòn.':'Calls down lightning every other attack.',
 'Vương Miện':'Crowned',
 'Được giáp hộ mệnh hoặc lính hộ vệ khi giao chiến.':'Gains a shield or calls allies when combat begins.',
 'Tiếng hú bầy đàn':'Pack Howl',
 'Thành lũy':'Bulwark',
 'Mưa tên':'Arrow Rain',
 'Phân bóng':'Shadow Split',
 'Đèn dẫn hồn':'Soul Lantern',
 'Mưa lông vũ':'Feather Storm',
 'Lưỡi hái':'Scythe',
 'Suối độc':'Venom Geyser',
 'Cơn khát':'Bloodlust',
 'Giày xéo':'Trample',
 'Bùng cháy':'Flare',
 'Kén tơ':'Silk Cocoon',
 'Vồ mồi':'Pounce',
 'Cắn xé':'Rend',
 'Nhảy chồm':'Leap',
 'Đập khiên':'Shield Bash',
 'Húc thẳng':'Charge',
 'Phá thế':'Guard Break',
 'Song tiễn':'Twin Arrows',
 'Quạt tên':'Arrow Fan',
 'Lùi bắn':'Retreating Shot',
 'Tên xuyên giáp':'Piercing Arrow',
 'Bước ma':'Ghost Step',
 'Hút máu':'Life Drain',
 'Hơi lạnh':'Frost Breath',
 'Chữa lành':'Mend',
 'Lời nguyền':'Curse',
 'Gai nhọn':'Thorns',
 'Bổ nhào':'Dive',
 'Vuốt chéo':'Cross Claw',
 'Chém đôi':'Double Slash',
 'Chém ngang':'Cleave',
 'Dịch độc':'Venom',
 'Phun axít':'Acid Spit',
 'Đầm lầy':'Bog',
 'Siêu âm':'Sonic Pulse',
 'Đâm thương':'Lance Thrust',
 'Hỏa cầu':'Fireball',
 'Lửa xoáy':'Fire Spiral',
 'Than hồng':'Embers',
 'Tơ độc':'Venom Web',
 'Bẫy tơ':'Web Snare',
 'Cần đủ 100 bản đồ.':'The world must contain exactly 100 maps.',
 'Sai thiết kế ':'Invalid design for ',
 'Sai hồ sơ ':'Invalid profile for ',
 'Thông số bản đồ ':'The settings for map ',
 ' không hợp lệ.':' are invalid.',
 'Sai trùm ':'Invalid boss ',
 'Sai mốc hồi sinh hoặc vị trí.':'Invalid respawn time or position.',
 'Độ khó không hợp lệ':'Invalid difficulty',
 'Khóa đường':'Route locked',
 'Hồi sinh':'Respawned',
 ' xuất hiện':' appears',
 'Chưa đủ điều kiện':'Map objectives incomplete',
 'Thiếu lựa chọn':'Choose an answer and a gift',
 'Kết thúc chưa mở':'Ending locked',
 'Vỡ giáp':'Armor broken',
 'Dùng Sóng chuông ở gần để phá giáp':'Use Bell Wave at close range to break armor',
 'Hộ giáp':'Shielded',
 'Giai đoạn ':'Phase '
});

// The seed belongs to the map. Each first kill has two independent draws.
// Enemy movement, retries and save restoration never advance a loot stream.
const LOOT_RADIUS=85;
const LOOT_ODDS={orb:12,herb:5};
register17({'Đầy máu':'HP full'});
function lootChance(k,id,kind,world=DEFAULT){
 const seed=world.maps[k-1].seed;
 let x=seed^Math.imul(k,0x9e3779b1)^Math.imul(id+1,0x85ebca77)^(kind==='orb'?0x42f012b1:0x37a141ab);
 x=Math.imul(x^(x>>>16),0x7feb352d);
 x=Math.imul(x^(x>>>15),0x846ca68b);
 return ((x^(x>>>16))>>>0)*100/4294967296
}
function lootKinds(k,id,world=DEFAULT){
 return ['orb','herb'].filter(kind=>lootChance(k,id,kind,world)<LOOT_ODDS[kind])
}
function lootDrops(s,k,r=s.history[k],world=DEFAULT){
 const tally={orb:0,herb:0};
 for(let i=0;i<MOB_COUNT;i++)if(r.seen[i]){
  if(lootChance(k,i,'orb',world)<LOOT_ODDS.orb)tally.orb++;
  if(lootChance(k,i,'herb',world)<LOOT_ODDS.herb)tally.herb++
 }
 return tally
}
function validLoot(s,k,r,world=DEFAULT){
 if(!Number.isSafeInteger(r.xp)||r.xp<0||r.xp>r.first||
    !Array.isArray(r.bonus)||r.bonus.length>2*r.first||r.first===MOB_COUNT&&r.bonus.length)return false;
 const ids=new Set();
 let accounted=r.xp;
 for(const p of r.bonus){
  if(!p||!Number.isSafeInteger(p.id)||p.id<0||p.id>=MOB_COUNT||!r.seen[p.id]||
     !Number.isFinite(p.x)||!Number.isFinite(p.y)||p.x<0||p.x>FIELD_W||p.y<0||p.y>FIELD_H||
     !lootKinds(k,p.id,world).includes(p.kind))return false;
  const token=p.id*2+(p.kind==='herb'?1:0);
  if(ids.has(token))return false;
  ids.add(token);
  if(p.kind==='orb')accounted++
 }
 return accounted===lootDrops(s,k,r,world).orb
}
function lootRoll(e,m){
 const k=e.def.id,id=m.i;
 if(m.boss||!e.rec.seen[id])return;
 const kinds=lootKinds(k,id,e.world);
 for(const kind of kinds){
  const side=kinds.length===1?0:kind==='orb'?-1:1;
  e.rec.bonus.push({...safeDropPos(e,m.x+17*side,m.y+10*side),id,kind})
 }
}
function lootGrab(e,all=false){
 const r=e.rec,h=e.hero;
 if(!r.bonus.length)return false;
 let xp=false,keep=0;
 for(const p of r.bonus){
  if(!all&&(p.x-h.x)**2+(p.y-h.y)**2>LOOT_RADIUS**2){r.bonus[keep++]=p;continue}
  let msg;
  if(p.kind==='orb'){
   r.xp++;xp=true;msg='+1 XP'
  }else{
   const gain=Math.min(h.max-h.hp,Math.ceil(h.max*.04));
   h.hp+=gain;msg=gain?'+'+gain+' HP':tr('Đầy máu')
  }
  event(e,p,'heal',24,msg);
  e.fx.at(-1).pickup=p.kind;
  e.dirty=true
 }
 r.bonus.length=keep;
 return xp
}

// Rewards are properties of the first seals on a map, never of the revival clock.
function newKit(){return {rank:[1,1,1,1],forge:Array(20).fill(0),slots:[-1,-1]}}
function relicId(k){return (k-1)%10===0?(k-1)/10:(k-1)%10===4?10+(k-5)/10:-1}
const relicNames=['Mũi thương Gạc Ngọc','Lao Đưa Đò','Kiếm Giữ Thành','Nanh Sóng Lục','Bút Kiếm Đỏ','Thương Sao Băng','Búa Gọi Sấm','Kiếm Lông Quạ','Rìu Nanh Rồng','Kiếm Của Vô Danh','Lá Rừng Thánh','Đèn Gọi Bóng','Khiên Thợ Nề','Vỏ Ốc Thì Thầm','Ấn Son Tu Viện','Hoa Hồng Trong Băng','Găng Tay Lò Sấm','Trâm Đầu Quạ','Trứng Phượng Hoàng','Vương Miện Vỡ'];
const shards=['Mảnh chuông','Quặng sao'];
// Total costs at each forge tier. Prices and unspent materials share a single
// ledger, so removing a weapon never refunds or duplicates its upgrades.
const FORGE_COST=[{blue:0,pink:0},{blue:1,pink:1},{blue:3,pink:3},{blue:5,pink:5}];
function inventory(s){
 let blue=0,pink=0,ids=[],kit=s.kit;
 for(let [k,r] of Object.entries(s.history)){
  if(r.taken&1)blue++;
  if(r.taken&2)pink++;
  if(r.taken&4)ids.push(relicId(+k))
 }
 for(const l of kit.forge){pink-=FORGE_COST[l].pink;blue-=FORGE_COST[l].blue}
 return {blue,pink,ids}
}
// XP is derived from seals, collected orbs and completed boss fights.
// Replaying a map or reloading a save cannot award a second copy.
function progression(s){
 let xp=0;
 for(const [n,r] of Object.entries(s.history))xp+=r.first+r.xp+(r.won&&n%10===0?30:0);
 const level=Math.min(50,1+Math.floor(xp/270)),earned=Math.min(196,Math.floor(xp/68));
 const points=earned-s.kit.rank.reduce((sum,v)=>sum+v-1,0);
 return {xp,level,earned,points,into:level===50?0:xp%270,next:level===50?0:270}
}
function levelStats(s,h){
 const level=progression(s).level,growth=(level-1)*99/49;
 return {level,atk:+h.hit+.54*growth+s.gifts[0]*1.9,max:+h.hp+Math.floor(2.65*growth)+s.gifts[1]*10,
  potionBonus:Math.round(.85*growth)}
}
function refreshLevel(e){
 const h=e.hero,stats=levelStats(e.s,e.conf.G01);
 if(stats.level===h.level)return;
 const old=h.max;Object.assign(h,stats);
 h.hp=Math.min(h.max,h.hp+h.max-old);
 event(e,h,'heal',36,'Lên cấp '+h.level);e.dirty=true
}
function validKit(s,valid,world=DEFAULT){
 let k=s.kit;
 if(!k||!Array.isArray(k.rank)||k.rank.length!==4||k.rank.some(x=>!valid(x,1,50))||!Array.isArray(k.forge)||k.forge.length!==20||k.forge.some(x=>!valid(x,0,3))||!Array.isArray(k.slots)||k.slots.length!==2)return false;
 for(let [n,r] of Object.entries(s.history)){
  let v=count(r.first),mask=(v>=2?1:0)|(v>=7?2:0)|(v>=4&&relicId(+n)>=0?4:0);
  if(!validLoot(s,+n,r,world)||!valid(r.taken,0,7)||(r.taken&~mask)||!Array.isArray(r.drops)||r.drops.length>3)return false;
  let used=r.taken;for(let p of r.drops){
   if(!p||![1,2,4].includes(p.bit)||p.bit&used||!Number.isFinite(p.x)||!Number.isFinite(p.y)||p.x<0||p.x>FIELD_W||p.y<0||p.y>FIELD_H)return false;
   used|=p.bit
  }
  if(mask!==used||v===MOB_COUNT&&r.drops.length)return false
 }
 let v=inventory(s);
 return progression(s).points>=0&&v.blue>=0&&v.pink>=0&&k.forge.every((l,i)=>!l||v.ids.includes(i))&&k.slots.every((id,i)=>id===-1||v.ids.includes(id)&&Math.floor(id/10)===i)
}
function safeDropPos(e,x,y){
 const pad=14,w=e.bounds.w,h=e.bounds.h;
 const point=(a,b)=>({x:clamp(a,51,w-51),y:clamp(b,51,h-51)});
 const free=p=>e.blocks.every(b=>dist(p,b)>=b.r+pad);
 const p=point(x,y);if(free(p))return p;
 // Sample deterministic nearby positions before falling back to a clear grid.
 for(let r=16;r<=192;r+=16)for(let i=0;i<24;i++){
  const q=point(x+Math.cos(i*TAU/24)*r,y+Math.sin(i*TAU/24)*r);
  if(free(q))return q;
 }
 for(let a=64;a<w-51;a+=64)for(let b=64;b<h-51;b+=64){let q=point(a,b);if(free(q))return q}
 return p;
}
function drop(e,m){
 let v=count(e.rec.first),bit=v===2?1:v===7?2:v===4&&relicId(e.def.id)>=0?4:0;
 if(bit)e.rec.drops.push({...safeDropPos(e,m.x,m.y),bit});
 lootRoll(e,m);refreshLevel(e);
 if(v===MOB_COUNT)grab(e,true)
}
function grab(e,all=false){
 let r=e.rec;
 if(r.bonus.length&&lootGrab(e,all))refreshLevel(e);
 if(!r.drops.length)return;
 r.drops=r.drops.filter(p=>{
  if(!all&&dist(e.hero,p)>+e.world.design.G01.radius)return true;
  let i=relicId(e.def.id),title=p.bit===4?relicNames[i]:shards[p.bit-1];
  r.taken|=p.bit;event(e,p,'heal',30,'+ '+title);e.dirty=true;
  if(p.bit===4){let slot=+(i>=10);if(e.s.kit.slots[slot]===-1)e.s.kit.slots[slot]=i}
  e.last=title+' · I mở túi';return false
 })
}
function equip(e,i){
 if(!Number.isInteger(i)||!inventory(e.s).ids.includes(i))return false;
 let slots=e.s.kit.slots;slots[+(i>=10)]=i;e.dirty=true;return true
}
function unequip(e,slot){
 if((slot!==0&&slot!==1)||e.s.kit.slots[slot]===-1)return false;
 e.s.kit.slots[slot]=-1;e.dirty=true;return true
}
function compareItem(e,id){
 if(!Number.isInteger(id)||id<0||id>=relicNames.length)return null;
 const ledger=inventory(e.s);
 if(!ledger.ids.includes(id))return null;
 const kit=e.s.kit,slot=+(id>=10),currentId=kit.slots[slot],level=kit.forge[id];
 const cost=FORGE_COST[level],next=FORGE_COST[level+1];
 const blue=next?next.blue-cost.blue:0,pink=next?next.pink-cost.pink:0;
 const canForge=!!next&&blue<=ledger.blue&&pink<=ledger.pink;
 // Do not briefly mutate the real slots during a preview. Also recalculate
 // the set bonus on each side because a single replacement can break a pair.
 const preview={slots:kit.slots.slice(),forge:kit.forge.slice(),rank:kit.rank};
 const now=kitStats(e);
 preview.slots[slot]=-1;
 const without=kitStats(e,preview);
 preview.slots[slot]=id;
 const after=kitStats(e,preview);
 let upgraded=null;
 if(next){preview.forge[id]++;upgraded=kitStats(e,preview)}
 return {slot,id,currentId,level,now,after,without,upgraded,blue,pink,canForge}
}
function forge(e,i){
 if(!compareItem(e,i)?.canForge)return false;
 e.s.kit.forge[i]++;e.dirty=true;return true
}
function upgrade(e,i,steps=1){
 const k=e.s.kit;
 if(!Number.isInteger(i)||i<0||i>=4||!Number.isInteger(steps)||steps<1||steps>49)return false;
 const cost=upgradeCost(k.rank[i]);
 if(!cost)return false;
 const n=Math.min(steps,50-k.rank[i],Math.floor(progression(e.s).points/cost));
 if(!(n>0))return false;
 k.rank[i]+=n;e.dirty=true;return true
}
function kitStats(e,kit=e.s.kit){
 let {rank:r,slots:[a,b],forge:f}=kit,c=e.def.chapter,g=e.world.design.G01,z=e.world.design.S01;
 const link=a===c-1&&b===c+9,step=5/49;
 return {blade:1+((r[0]-1)*step*g.blade+(a<0?0:5+3*f[a]+(a===c-1?8:0)))/100,
 wave:1+(r[1]-1)*step*g.wave/100,dodge:(r[2]-1)*step*z.dodge,heal:(r[3]-1)*step*g.heal,link,
 armor:b<0?0:(4+2*f[b]+(b===c+9&&e.boss?+z.ward:0))/100,
 special:link?c:0}
}
const spells=[
 ['thorns','Rừng Gai Thức Giấc','Thoát khỏi ba vệt gai đang giao nhau.'],
 ['bound','Gạc Xé Trăng','Né cú nhảy rồi bước vào tâm vòng gai.'],
 ['tide','Triều Ngược','Cắt ngang hai con sóng lệch nhịp.'],
 ['souls','Đò Chở Vong','Lách giữa hai luồng ma trơi từ hai bờ.'],
 ['siege','Cổng Thành Đổ','Chạy ngang đường khiên húc.'],
 ['quake','Đá Táng Quân','Tránh tâm địa chấn rồi né hai bên.'],
 ['venom','Vũ Khúc Nọc Xanh','Bước ra khỏi dải độc xoắn.'],
 ['coil','Vòng Siết Đáy Hồ','Rời vòng trong trước khi nọc khép lại.'],
 ['cross','Thập Tự Đỏ','Chạy chéo rồi đổi hướng tránh chữ X.'],
 ['bells','Lễ Cầu Hồn','Né từng tiếng chuông dọc đường đi.'],
 ['crystal','Lồng Pha Lê','Lách qua khe giữa các cột băng.'],
 ['blizzard','Bão Tuyết Mù','Băng qua vệt tuyết trước khi nó đổi trục.'],
 ['forge','Đe Trời Sập','Lùi khỏi búa rồi tránh lửa bắn ngang.'],
 ['bolt','Lưới Lôi Đình','Rời đường sét song song và đổi làn.'],
 ['flight','Bóng Quạ Bổ Nhào','Né đường bay, đề phòng cú quặt về.'],
 ['talons','Móng Vuốt Đêm','Né ba vết cào chéo sân.'],
 ['breath','Hỏa Tức Tận Thế','Vòng ra sau đầu rồng trước khi lửa quét.'],
 ['meteor','Mưa Tro Sao','Đổi hướng sau mỗi thiên thạch.'],
 ['throne','Phán Quyết Vương Quyền','Bước khỏi tâm kiếm rồi chạy qua hai vòng.'],
 ['eclipse','Nhật Thực Đen','Tránh kiếm quét và sóng tối chéo góc.']
];
function patterns(e,id){
 const v=e.world.design,p=[v.G02.stag,v.G02.ferry,v.G02.stone,v.G02.serpent,v.G02.abbot,v.S02.queen,v.S02.smith,v.S02.raven,v.S02.dragon,v.S02.king][id-1];
 let a=spells.slice(id*2-2,id*2);return a[0][0]===p?a:a.reverse()
}
function bossHP(w,d,mode="normal"){return Math.round(d.hp*difficultyHP(mode)*(100+ +w.design.S01.vitality)/100)}
const COMBO_NAMES=['Rễ truy đuổi','Dòng hồi lưu','Kẹp cửa thành','Nọc vờn chân','Thánh ấn đôi','Băng vỡ','Búa dội','Ảnh quạ','Hố dung nham','Kiếm phán xét'];
function special(e,m){
 const card=patterns(e,m.id)[m.casts%2],name=card[0],h=e.hero,o={x:m.x,y:m.y},p={x:h.x,y:h.y},a=Math.atan2(h.y-m.y,h.x-m.x),warn=+e.world.design.S01.warning+85-45*m.stage,hit=m.hit*(1.06+.035*m.stage);
 const point=(p,a,r)=>({x:p.x+r*Math.cos(a),y:p.y+r*Math.sin(a)});
 const tag=(center,r,delay=0,slow=false,angle=null,length=0)=>{
  let time=warn+delay;
  e.zones.push({...center,r,t:time,max:time,n:hit,slow,angle,length,royal:true,source:name})
 };
 const line=(p,a,r=30,t=0,len=740,slow=false)=>tag(p,r,t,slow,a,len);
 const crown=(q,n,r,b,delay,spin=0,slow=false)=>{for(let i=0;i<n;i++)tag(point(q,spin+i*TAU/n,r),b,delay,slow)};
 let c=m.cast={name,label:card[1],hint:card[2],t:0,warn,origin:o,aim:a,target:p,hops:[],waves:[],duration:warn+720};
 function leap(dest,delay,duration,lift,bend=0){
  let end={x:clamp(dest.x,94,W-94),y:clamp(dest.y,140,H-75)};
  c.hops.push({from:c.hops.at(-1)?.to||o,to:end,start:warn+delay-duration,duration,lift,bend});
  c.duration=Math.max(c.duration,warn+delay+430);return end
 }
 function burst(n,t=0,angle=a,fan=TAU,speed=1,q=null){
  c.waves.push({n,time:warn+t,angle,fan,speed,q});c.duration=Math.max(c.duration,warn+t+400)
 }
 m.aim=a;m.casts++;m.moves=0;
 switch(name){
  case 'thorns':for(let i=-1;i<=1;i++)line(point(p,a+Math.PI/2,95*i),a+i*.3,23,Math.abs(i)*370,310,true);break;
  case 'bound':{let dest=leap(p,0,500,75);tag(dest,102);crown(dest,7,161,56,540,.2);break}
  case 'tide':for(let i=-1;i<=1;i++)line(point(p,0,i*160),Math.PI/2,50,(i+1)*310,680,true);break;
  case 'souls':for(let i of [-1,1]){let q={x:p.x+275*i,y:p.y};tag(q,45,0);burst(7,i===1?300:0,i>0?Math.PI:0,1.82,1.1,q)}break;
  case 'siege':{let dest=leap(point(p,a,95),0,320,9);line({x:(o.x+dest.x)/2,y:(o.y+dest.y)/2},a,51,0,dist(o,dest)/2);tag(dest,128,420);break}
  case 'quake':tag(p,105);for(let i of [-1,1])tag(point(p,0,i*162),95,460);burst(9,220);break;
  case 'venom':for(let i=0;i<10;i++)tag(point(p,a+i*.83,22*i),64,100*i,true);break;
  case 'coil':crown(p,8,175,61,0,a,true);crown(p,5,68,70,630,a,true);break;
  case 'cross':for(let i=0;i<4;i++)line(p,(i%2)*Math.PI/2+(i>1?.785:0),30,i>1?650:0);break;
  case 'bells':for(let i=0;i<4;i++)tag(point(p,a,i*92-80),78,i*285);burst(10,315);break;
  case 'crystal':crown(p,6,159,53,0,0,true);tag(p,113,540,true);burst(12,550);break;
  case 'blizzard':for(let i=-1;i<2;i++){line(point(p,0,i*173),1.571,24,0,700,true);line(point(p,1.571,i*155),0,28,600,1110,true)}break;
  case 'forge':{let dest=leap(p,0,460,61);tag(dest,135);burst(12,120,a);burst(10,460,a+.23);break}
  case 'bolt':for(let i=0;i<5;i++)line(point(p,a+1.571,(i-2)*109),a,26,i%2?550:0);break;
  case 'flight':{let dest=leap(point(p,a,170),0,480,90,36);line(p,a,53);leap(o,610,450,50,-39);line(p,a-.15,54,610);tag(dest,80,280);break}
  case 'talons':for(let i=-1;i<=1;i++)line(point(p,a+1.571,i*119),a-.52,31,(i+1)*205,345);burst(7,400,a,1.73);break;
  case 'breath':for(let i=-2;i<=2;i++){let d=a+i*.28;line(point(o,d,275),d,32,(i+2)*165,275);burst(4,(i+2)*165,d,.36,1.15)}break;
  case 'meteor':for(let i=0;i<7;i++)tag(point(p,2.4*i,84*Math.sqrt(i)),79,i*174);burst(12,300);break;
  case 'throne':tag(p,100);crown(p,6,150,58,380);crown(p,12,244,60,790);burst(8,350);break;
  case 'eclipse':for(let i=0;i<4;i++){line(p,a+Math.PI/4*i,28,i*248);burst(6,i*248,a+.27*i,TAU,.84+i*.09)}break
 }
 // The second phase reads where the player dodged and signals a new
 // chapter-specific counter. No damage is applied before its own warning.
 if(m.stage>1){
  c.combo=COMBO_NAMES[m.id-1];c.comboStart=warn+(m.id===8?610:125);
  c.comboTime=c.comboStart+(m.stage===3?610:745);
  c.duration=Math.max(c.duration,c.comboTime+285)
 }
 if(m.stage>2)tag(o,116,760,true)
}
function bossCounter(e,m,c){
 const h=e.hero,a=Math.atan2(h.y-m.y,h.x-m.x),p={x:h.x,y:h.y};
 const tag=(q,r,delay=0,slow=false,angle=null,length=0)=>{
  let t=c.comboTime-c.comboStart+delay;
  e.zones.push({x:q.x,y:q.y,r,t,max:t,n:m.hit*.92,slow,angle,length,royal:true,source:c.combo})
 };
 const at=(r,b=a)=>({x:p.x+Math.cos(b)*r,y:p.y+Math.sin(b)*r});
 const lane=(q,b,r,delay=0)=>tag(q,r,delay,false,b,580);
 const wave=(n,angle,fan,speed,delay=0)=>c.waves.push({n,time:c.comboTime+delay,angle,fan,speed});
 c.counterTarget=p;m.aim=a;
 switch(m.id){
  case 1:tag(p,82,0,true);tag(at(114),52,175,true);break;
  case 2:lane(p,a+Math.PI/2,44);wave(4,a,1.55,.83);break;
  case 3:for(let j of [-1,1])lane(at(98*j,a+Math.PI/2),a,46);break;
  case 4:for(let j=0;j<3;j++)tag(at(66,a+TAU*j/3),54,j*90,true);break;
  case 5:tag({x:W-p.x,y:H-p.y},88);tag(p,85,135);break;
  case 6:tag(p,109,0,true);wave(9,a+.3,TAU,1.19);break;
  case 7:lane(p,a,42);lane(p,a+Math.PI/2,28,220);break;
  case 8:lane(p,a-.35,36);wave(5,a-.2,1.4,1.3);break;
  case 9:tag(p,112);for(let j of [-1,1])tag(at(158,a+j*1.45),82,164);break;
  case 10:lane(p,a+.67,34);lane(p,a-.67,34,160);wave(7,a-.19,TAU,1.13);break
 }
 if(m.stage===3)wave(6,a+.2,TAU,.88,195);
 event(e,m,'ring',78,c.combo);
 // A recovery step is tangent to the escape route. Keep the boss visible
 // and avoid colliding with the final movement of the preceding attack.
 const d=m.casts%2?1:-1,side=a+d*Math.PI/2;
 const to={x:clamp(m.x+Math.cos(side)*88,94,W-94),y:clamp(m.y+Math.sin(side)*88,142,H-75)};
 c.hops.push({from:{x:m.x,y:m.y},to,start:c.comboStart,duration:c.comboTime-c.comboStart,
  lift:[7,12,1,9,3,18,4,39,17,9][m.id-1],bend:18*d})
}
function casting(e,m,dt){
 let c=m.cast;if(!c)return false;
 c.t+=dt;
 for(let hop of c.hops){
  if(c.t<hop.start||hop.done)continue;
  let q=clamp((c.t-hop.start)/hop.duration,0,1),u=q*q*(3-2*q),z=Math.sin(q*Math.PI);
  let x=hop.from.x+(hop.to.x-hop.from.x)*u-Math.sin(c.aim)*z*hop.bend,y=hop.from.y+(hop.to.y-hop.from.y)*u+Math.cos(c.aim)*z*hop.bend;
  move(e,m,x-m.x,y-m.y,true);m.lift=z*hop.lift;hop.done=q>=1;
  if(hop.done)event(e,m,'pulse',102)
 }
 if(c.combo&&!c.counterTarget&&c.t>=c.comboStart)bossCounter(e,m,c);
 for(let b of c.waves)if(c.t>=b.time&&!b.done){b.done=true;volley(e,{...m,...b.q,aim:b.angle},b.n,b.fan,0,b.speed)}
 if(c.t>=c.duration){m.cast=null;m.lift=0;m.cool=260;m.wind=0}
 return true
}
function inside(z,h){
 const pad=Math.round((h.r||17)*.65);
 if(z.angle==null)return dist(z,h)<=z.r+pad;
 let a=z.angle,x=h.x-z.x,y=h.y-z.y;
 return Math.abs(x*Math.cos(a)+y*Math.sin(a))<=z.length+pad&&Math.abs(y*Math.cos(a)-x*Math.sin(a))<=z.r+pad
}

if(typeof register17==='function')register17({
 'Mũi thương Gạc Ngọc':'Jade Antler Spear',
 'Lao Đưa Đò':'Ferryman’s Javelin',
 'Kiếm Giữ Thành':'Citadel Sword',
 'Nanh Sóng Lục':'Green Tide Fang',
 'Bút Kiếm Đỏ':'Crimson Quillblade',
 'Thương Sao Băng':'Falling Star Spear',
 'Búa Gọi Sấm':'Thunder Hammer',
 'Kiếm Lông Quạ':'Raven Feather Sword',
 'Rìu Nanh Rồng':'Dragonfang Axe',
 'Kiếm Của Vô Danh':'Sword of the Nameless',
 'Lá Rừng Thánh':'Sacred Grove Leaf',
 'Đèn Gọi Bóng':'Spirit Lantern',
 'Khiên Thợ Nề':'Mason’s Shield',
 'Vỏ Ốc Thì Thầm':'Whispering Shell',
 'Ấn Son Tu Viện':'Abbey Seal',
 'Hoa Hồng Trong Băng':'Frozen Rose',
 'Găng Tay Lò Sấm':'Stormforge Gauntlet',
 'Trâm Đầu Quạ':'Raven Brooch',
 'Trứng Phượng Hoàng':'Phoenix Egg',
 'Vương Miện Vỡ':'Broken Crown',
 'Mảnh chuông':'Bell Shard',
 'Quặng sao':'Star Ore',
 'I mở túi':'Press I for inventory',
 'Lên cấp ':'Level up ',
 'Rừng Gai Thức Giấc':'Waking Thorns',
 'Thoát khỏi ba vệt gai đang giao nhau.':'Get clear of the three crossing rows of thorns.',
 'Gạc Xé Trăng':'Moonbreaker Antlers',
 'Né cú nhảy rồi bước vào tâm vòng gai.':'Dodge the leap, then step inside the thorn ring.',
 'Triều Ngược':'Riptide',
 'Cắt ngang hai con sóng lệch nhịp.':'Cross the waves one at a time.',
 'Đò Chở Vong':'Ferry of Souls',
 'Lách giữa hai luồng ma trơi từ hai bờ.':'Weave between the wisps from both banks.',
 'Cổng Thành Đổ':'Fallen Gate',
 'Chạy ngang đường khiên húc.':'Sidestep the shield charge.',
 'Đá Táng Quân':'Stone Burial',
 'Tránh tâm địa chấn rồi né hai bên.':'Leave the epicenter, then dodge the side impacts.',
 'Vũ Khúc Nọc Xanh':'Venom Dance',
 'Bước ra khỏi dải độc xoắn.':'Step clear of the venom spiral.',
 'Vòng Siết Đáy Hồ':'Deep Coil',
 'Rời vòng trong trước khi nọc khép lại.':'Leave the inner ring before the venom closes in.',
 'Thập Tự Đỏ':'Crimson Cross',
 'Chạy chéo rồi đổi hướng tránh chữ X.':'Run diagonally, then turn to avoid the X.',
 'Lễ Cầu Hồn':'Requiem',
 'Né từng tiếng chuông dọc đường đi.':'Dodge each toll as you move.',
 'Lồng Pha Lê':'Crystal Cage',
 'Lách qua khe giữa các cột băng.':'Slip between the ice pillars.',
 'Bão Tuyết Mù':'Whiteout',
 'Băng qua vệt tuyết trước khi nó đổi trục.':'Cross the snow before it shifts direction.',
 'Đe Trời Sập':'Falling Anvil',
 'Lùi khỏi búa rồi tránh lửa bắn ngang.':'Back away from the hammer, then dodge the flames.',
 'Lưới Lôi Đình':'Lightning Grid',
 'Rời đường sét song song và đổi làn.':'Dodge the parallel bolts, then switch lanes.',
 'Bóng Quạ Bổ Nhào':'Raven Dive',
 'Né đường bay, đề phòng cú quặt về.':'Dodge the dive and watch for the return pass.',
 'Móng Vuốt Đêm':'Night Talons',
 'Né ba vết cào chéo sân.':'Dodge three diagonal claw strikes.',
 'Hỏa Tức Tận Thế':'Doomfire Breath',
 'Vòng ra sau đầu rồng trước khi lửa quét.':'Get behind the dragon before the flames sweep past.',
 'Mưa Tro Sao':'Starfall',
 'Đổi hướng sau mỗi thiên thạch.':'Change direction after each meteor.',
 'Phán Quyết Vương Quyền':'Royal Judgment',
 'Bước khỏi tâm kiếm rồi chạy qua hai vòng.':'Leave the center, then run through both rings.',
 'Nhật Thực Đen':'Dark Eclipse',
 'Tránh kiếm quét và sóng tối chéo góc.':'Evade the sword sweep and diagonal shadow waves.',
 'Rễ truy đuổi':'Chasing Roots',
 'Dòng hồi lưu':'Undertow',
 'Kẹp cửa thành':'Closing Gates',
 'Nọc vờn chân':'Creeping Venom',
 'Thánh ấn đôi':'Twin Seals',
 'Băng vỡ':'Shattered Ice',
 'Búa dội':'Hammer Echo',
 'Ảnh quạ':'Raven Shadow',
 'Hố dung nham':'Lava Pit',
 'Kiếm phán xét':'Sword of Judgment'
});

const rad=Math.PI/180;
const ease=t=>{t=clamp(t,0,1);return t*t*(3-2*t)};
const curve=(dt,up,down)=>dt<0?0:dt<up?ease(dt/up):1-ease((dt-up)/down);
function impact(e,z){
 let last=e.fx.at(-1);Object.assign(last,{type:'impact',royal:true,angle:z.angle,length:z.length,source:z.source,ttl:310,life:310})
}
// The local joint angles feed the same skeleton in the arena and the rehearsal room.
// Torso, head, upper arm, forearm, hand, free arm, wing and trailing fabric at wind-up and contact.
const posing={
 thorns:[[-8,22,-15,10,4,12,0,18],[15,-22,27,18,0,18,0,-15]],
 bound:[[-15,15,-18,-22,0,-31,0,-15],[18,-19,32,11,0,20,0,24]],
 tide:[[-12,-8,17,10,12,-36,0,22],[16,9,-26,-18,-24,21,0,-26]],
 souls:[[6,-22,-11,26,6,20,0,15],[-9,7,25,-19,24,-27,0,-16]],
 siege:[[-11,-7,24,22,0,8,0,6],[15,9,-27,-13,13,-9,0,-10]],
 quake:[[-12,-4,-28,-46,0,-13,0,10],[18,8,28,10,-6,19,0,-11]],
 venom:[[-16,27,-12,9,0,5,0,-17],[17,-18,18,-3,0,0,0,21]],
 coil:[[19,-23,-5,9,0,0,0,16],[-14,27,22,0,0,0,0,-18]],
 cross:[[-8,-10,34,-14,3,-15,0,10],[12,15,-12,4,-39,21,0,-15]],
 bells:[[7,-13,-25,12,10,21,0,-14],[-14,12,21,-9,37,-28,0,19]],
 crystal:[[-7,-9,11,-18,37,-19,0,-16],[14,11,-14,23,-34,31,0,17]],
 blizzard:[[14,-18,18,14,19,33,0,23],[-13,17,-33,-17,-16,-32,0,-24]],
 forge:[[-12,-5,13,18,10,13,0,6],[15,9,-46,-49,-106,-20,0,-18]],
 bolt:[[8,-14,14,-10,-6,-17,0,-9],[-10,16,-10,3,-12,21,0,17]],
 flight:[[-13,11,-32,-24,-11,-10,-29,20],[16,-9,25,17,31,-7,27,-18]],
 talons:[[11,-13,25,9,20,19,21,-10],[-16,11,-39,-19,-28,-16,-17,19]],
 breath:[[-11,-19,4,6,0,-10,-22,-17],[9,17,32,0,0,12,16,17]],
 meteor:[[7,31,7,-7,0,13,29,19],[-11,-15,16,7,0,-12,-31,-20]],
 throne:[[-11,-5,-19,-14,-18,16,0,24],[14,13,27,17,27,-18,0,-19]],
 eclipse:[[9,-12,25,17,25,-13,0,12],[-9,14,-38,-21,-36,14,0,-17]]
};
// Direction-specific motion profiles chosen by the visual crew are shared by
// the in-game rigs, the bestiary, and the contact tests.
const motionCrew=typeof TEAM17==='undefined'?{}:TEAM17;
const inkCrew=motionCrew.G06||{trail:'spirit',mark:'diamond',banner:'cloth'};
const paceCrew=motionCrew.S06||{stride:'35',flap:'22',windup:'15'};
const heroCrew=motionCrew.H10||{scarf:'amber',stance:'guard',follow:'long'};
const mobCrew=motionCrew.N11||{gait:'prowl',glow:'emerald',cast:'sweep'};
const royalCrew=motionCrew.B12||{regalia:'rune',poise:'tower',finish:'recoil'};
// Artist keyframes use degrees in actor-local space, positive to the front.
// Each action goes from neutral through anticipation, lift, strike and recovery
// to neutral. The recovery half is scaled to the actual attack duration.
const motionTimes=[0,.2,.5,1,1.25,1.5];
const noOffsets=[0,0,0],maxOffsets=[6,12,5];
function motionOffsets(crew,phase){
 if(!crew.keys||crew.keys.length!==4||!(phase>0&&phase<1.5))return noOffsets;
 let i=0;
 while(phase>motionTimes[i+1])i++;
 const a=crew.keys[i-1]||noOffsets,b=crew.keys[i]||noOffsets;
 const weight=ease((phase-motionTimes[i])/(motionTimes[i+1]-motionTimes[i]));
 return maxOffsets.map((r,n)=>clamp((Number(a[n])||0)*(1-weight)+(Number(b[n])||0)*weight,-r,r))
}
const monsterSilhouettes=[
 // lift, pitch, recoil, swing, jaw opening, free arm, tail, air attack height
 [ 3, 9,19,12,32,0,16,10], [ 2, 9,13,39, 3,21, 1, 1],
 [ 2, 6,12, 6, 0,29, 4, 0], [ 4,17,18,24, 0, 8,20,12],
 [ 1, 7,11,19, 0,26,13, 6], [ 8,21,13,15, 0, 4,14,13],
 [ 2,14,11,37, 6,16, 4, 3], [ 5,19,14,18,26,12, 5,10],
 [ 6,23,14,19, 0, 0,17,13], [ 5, 9,13,24, 0, 8,15, 6],
 [ 5,14,16,20, 0, 0,26,10], [ 3,12,14, 8,26,13, 6, 5]
];
function creaturePose(e,m){
 const k=m.kind,t=e.age,index=m.i||0,v=m.variant||0;
 const [lift,pitch,recoil,reach,mouth,guard,tail,up]=monsterSilhouettes[k];
 const stride=Math.max(1,+paceCrew.stride),speed=ease(m.strideWeight||0);
 const cycle=(m.footPhase||0)*Math.PI/(stride*[.65,.59,.58,.7,.5,.64,.67,.69,.56,.97,.7,.43][k]);
 const step=Math.sin(cycle)*speed,stance=Math.cos(cycle)*speed;
 const breath=Math.sin(t*.0037+index),flutter=Math.sin(t*(k===8?.024:.015)+index*.51),sway=Math.cos(t*.0053+index*.33);
 const hit=curve(t-(m.hurtAt??-1e5),42,202),death=m.hp===0?ease((t-(m.deathAge??t))/450):0;
 const skill=m.skill||'attack',phase=m.wind>0?clamp(1-m.wind/Math.max(1,m.delay||m.wind),0,1):0;
 const elapsed=t-(m.struck??-1e5);
 const anticip=ease(phase/.66)*(1-ease((phase-.66)/.34));
 let contact=phase>0?ease((phase-.66)/.34):elapsed>=0?1-ease(elapsed/355):0;
 const twin=skill==='twice'||skill==='double';
 if(twin)contact=Math.max(contact,curve(elapsed-127,104,180));
 if(m.dash>0)contact=1;
 const slash=['cleave','rend','talons','swoop','lance','scythe','feather'].includes(skill);
 const jump=['leap','rush','swoop','charge','blink','shade','trample','feather'].includes(skill);
 const casting=['mend','chill','curse','web','snare','fire','spiral','ember','venom','spit','sonic','mire','thorns','shade','wisp','geyser','flare','cocoon','rain'].includes(skill);
 const flight=(k===5||k===8),spirit=(k===3||k===10),four=(k===0||k===9);
 const gait=mobCrew.gait==='spring'?1.32:mobCrew.gait==='stomp'?.86:1;
 const sweep=casting&&mobCrew.cast==='sweep',liftCast=casting&&!sweep;
 const force=contact-anticip*.75;
 let lean=.7*breath+speed*2.6-hit*recoil*.52+force*pitch*(slash?1.18:.72)+death*30;
 let head=-breath*2+.7*hit*recoil-anticip*7+contact*5-lean*.44-13*death;
 let upper=step*6+(slash?reach*1.38:reach)*force;
 let fore=step*3+force*reach*.51,wrist=-step*3+force*reach*.46,arm2=-step*8-guard*force;
 let wing=flutter*(+paceCrew.flap)*(1+v*.008),wing2=-wing*.7;
 let drop=breath*1.1-lift*Math.abs(step)*gait+anticip*2-contact*up*.34+death*11;
 let dive=-hit*3+contact*(m.ranged?1.8:5)-anticip*2.1;
 let tailAngle=tail*sway*.43+force*9;
 if(k===1){ // Tower shield stays over the breast as the axe comes down.
  upper=step*5+force*31;fore=11*force;wrist=12*force;arm2=(skill==='shield'?-18:9)*force+step*3;
 }
 if(k===2){ // The two drawing hands separate as the archer nocks.
  arm2=anticip*29-contact*8;upper=step*3+anticip*2-contact*7;
  fore=step*3+force*6;wrist=anticip*7;lean+=anticip*6-contact*3
 }
 if(k===4){
  upper=step*4+force*(sweep?21:8);fore=7*force;wrist=(sweep?13:5)*force;arm2=-force*22;
  drop+=liftCast?2*anticip-5*contact:0;
 }
 if(k===6){upper=step*8-force*43;fore=force*16;wrist=force*(slash?53:34);arm2=13*force}
 if(k===7){drop+=3*anticip-2*contact;head-=12*anticip+6*contact}
 if(k===9){upper+=step*3.1;wing=3*breath+step*3;wing2=0;head+=step*3.2}
 if(four)drop-=1.7*Math.max(0,stance);
 if(flight){
  wing=wing*.94-anticip*15+contact*11;wing2=-wing*.88;
  drop=-11+lift*.41*Math.sin(t*.006+index)-flutter*1.8+contact*6-anticip*4;
  dive+=contact*5;lean+=flutter*3-anticip*8;head+=anticip*4
 }
 if(spirit){
  drop=-6+lift*breath+anticip*3-up*contact*.74;
  wing=7*sway+4*force;wing2=-wing*.76;
  upper=7*sway+(sweep?24:15)*force;fore=6*breath-7*force;head-=3*breath
 }
 if(k===11){wing=12*step+force*13;wing2=-wing;head+=6*breath}
 if(k===0)head-=10*anticip;
 if(mobCrew.gait==='prowl')lean+=speed*2.1;
 if(mobCrew.gait==='stomp')drop+=Math.pow(Math.abs(stance),5)*2;
 lean-=anticip*(+paceCrew.windup-12)*.43;
 let jaw=mouth*force*.66+breath*2;
 switch(skill){
  case 'howl':head-=23*contact;lean-=9*contact;jaw+=18*contact;break;
  case 'bulwark':arm2-=30*force;lean-=6*contact;drop+=4*contact;break;
  case 'rain':upper-=23*force;head-=12*force;lean-=5*contact;break;
  case 'shade':tailAngle+=19*force;dive+=8*contact;drop-=6*anticip;break;
  case 'wisp':upper-=14*force;arm2+=31*force;wrist+=8*force;break;
  case 'feather':wing-=13*force;wing2+=15*force;head+=10*force;break;
  case 'scythe':lean+=5*force;upper+=9*force;arm2-=19*force;break;
  case 'geyser':head-=15*force;drop-=5*contact;jaw+=9*contact;break;
  case 'hunger':head+=14*force;wing+=14*contact;wing2-=11*contact;break;
  case 'trample':head+=12*force;lean+=6*force;drop-=3*anticip;break;
  case 'flare':tailAngle+=22*force;wing+=21*force;wing2-=18*force;break;
  case 'cocoon':wing+=16*force;wing2-=16*force;head-=8*contact;break;
 }
 let shoulderRoot=0;
 const keyPhase=m.dash>0?1:m.wind>0?phase:elapsed>=0?1+elapsed/710:0;
 if(!death&&keyPhase>0&&keyPhase<1.5){
  const [body,shoulder,neck]=motionOffsets(mobCrew,keyPhase);
  lean+=body;head+=neck;upper+=shoulder*(k===2?.55:1);
  // Wing and foreleg roots carry the shoulder motion for nonhumanoids.
  if(flight||k===10||k===11){wing+=shoulder;wing2-=shoulder*.72}
  if(four||k===7)shoulderRoot=shoulder*.65
 }
 const strideAngle=(four?15:flight?12:18)*step*gait;
 const swing=Math.max(0,stance),swing2=Math.max(0,-stance);
 const feet=flight?contact*22:jump?anticip*10:0;
 const knee=(k===2||k===6||k===1)?19:17;
 const fall=m.hp===0;
 let pose=fall?'death':hit>.35?'hurt':(m.wind>0||contact>.02)?skill:speed>.01?'walk':'idle';
 return {pose,anticipation:anticip,contact,drop:drop-(m.lift||0),dive,
  angle:{body:lean,head,jaw,
   upper,fore,blade:wrist,arm2,wing,wing2,
   tip:-wing*.38+(flight?9:3)*Math.cos(t*.015+index),tip2:-wing2*.46,
   tail:tailAngle,cloth:-speed*7+6*sway-7*force,
   thigh:strideAngle+feet+shoulderRoot,shin:knee*swing-strideAngle*.21-3*force,
   thigh2:-strideAngle+feet,shin2:knee*swing2+strideAngle*.21-3*force,
   back:-strideAngle-feet,knee:-swing2*18,
   back2:strideAngle-feet,knee2:-swing*18}}
}
function poseFrame(e,m){
 if(m!==e.hero&&!m.boss)return creaturePose(e,m);
 let t=e.age,hero=m===e.hero,king=!!m.boss,art=e.world.design.G06Rig,tune=e.world.design.S06Rig;
 let speed=ease(m.strideWeight||0),gait=(m.footPhase||0)*Math.PI/(+tune.stride*(king?1.7:hero?1:.8)),walk=Math.sin(gait)*speed,breath=Math.sin(t*.0037+(m.i||0)),beat=Math.sin(t*.009+(m.i||0));
 let anticipation=0,contact=0,pose='idle',comboPose=null,dive=0,drop=0;
 let [torso,head,arm,elbow,wrist,off,wing,cape]=[breath*1.7-speed*3,-breath*2,walk*7,Math.abs(walk)*5,-walk*6,-walk*10,beat* +tune.wings*.52,breath*4-speed*tune.cloak*.55];
 if(hero){
  let k=t-(m.swingAt??-1e5),a=t-(m.chimeAt??-1e5),v=t-(m.evadeAt??-1e5),f=t-(m.healAt??-1e5),hurt=t-(m.hurtAt??-1e5);
  let lunge=curve(k,94,heroCrew.follow==="snap"?183:249),coil=curve(k,42,55),ring=curve(a,86,450),roll=curve(v,76,213),drink=curve(f,160,310),hit=curve(hurt,65,235);
  pose=roll>.2?'roll':ring>.1?'wave':drink>.2?'flask':lunge>.02?'slash':'idle';
  torso+=({guard:-3,fencer:2,forward:5}[heroCrew.stance]||0);wrist+=({guard:-9,fencer:18,forward:8}[heroCrew.stance]||0);
  torso+=17*lunge-12*coil-13*ring+26*roll-11*hit;head+=-8*lunge-9*drink+8*roll;
  arm+=-53*lunge+14*coil-38*ring+26*roll;
  elbow+=20*lunge-9*ring;wrist+=114*lunge-25*coil+41*ring;
  off-=44*ring+15*roll+16*lunge+54*drink;cape+=+tune.cloak*(1.4*lunge+1.7*roll-ring);
  drop=12*roll+4*lunge+3*hit;dive=lunge*7+roll*4;contact=lunge;
  const [age,attack,release]=roll>.2?[v,76,213]:ring>.1?[a,86,450]:drink>.2?[f,160,310]:[k,94,heroCrew.follow==='snap'?183:249];
  let [body,shoulder,neck]=motionOffsets(heroCrew,age<=attack?age/attack:1+(age-attack)/(2*release));
  torso+=body;head+=neck;arm+=shoulder
 }else if(king&&m.cast){
  let c=m.cast,u=c.t/c.warn,v=+tune.anticipation/100;
  pose=c.name;anticipation=ease(u/v)*(1-ease((u-v)/(1-v)));contact=ease((u-v)/(1-v))*(1-ease((c.t-c.warn)/(c.duration-c.warn)));
  if(c.counterTarget&&c.comboTime>c.comboStart){
   comboPose=c.combo;
   const progress=clamp((c.t-c.comboStart)/(c.comboTime-c.comboStart),0,1);
   anticipation=Math.max(anticipation,ease(progress/.7)*(1-ease((progress-.7)/.3)));
   contact=Math.max(contact,ease((progress-.7)/.3)*(1-ease((c.t-c.comboTime)/285)));
  }
  let [a,b]=posing[pose],r=a.map((j,i)=>j*anticipation+b[i]*contact);
  if(pose==='bound'){r[0]*=art.bound==='rear'?-1:1;drop=art.bound==='crouch'?13*anticipation:-5*anticipation}
  if(pose==='flight'&&art.flight==='fold')r[6]*=-1;
  if(pose==='breath')r[1]+=art.breath==='recoil'?Math.sin(c.t*.028)*7*contact:9*contact;
  if(pose==='coil'&&art.coil==='sway')r[0]+=Math.sin(c.t*.009)*8*(anticipation+contact);
  if(pose==='eclipse'&&art.eclipse==='overhead'){r[2]-=44*anticipation;r[4]+=39*contact}
  torso-=r[0]*tune.lean/16;head-=r[1];arm+=r[2];elbow+=r[3];wrist+=r[4];off+=r[5];wing+=r[6]*tune.wings/24;cape+=r[7]*tune.cloak/16;
  let [body,shoulder,neck]=motionOffsets(royalCrew,u<=1?u:1+(c.t-c.warn)/(2*(c.duration-c.warn)));
  // All royal source frames face left, opposite the hero and the mobs.
  torso-=body;head-=neck;arm-=shoulder;wing-=shoulder*.55;
  let follow=curve(c.t-c.warn,(c.duration-c.warn)*.53,(c.duration-c.warn)*.47);
  torso+=({lean:-2,lunge:-5,tower:3}[royalCrew.poise]||0)*anticipation+follow*(royalCrew.finish==='recoil'?5:-6);
  head+=follow*(royalCrew.finish==='bow'?-9:4);cape+=follow*6;
  dive=(royalCrew.poise==='lunge'?-6:-2)*contact;
  drop+=['forge','quake' ,'siege'].includes(pose)?12*contact:3*anticipation;dive-=6*contact
 }else{
  anticipation=m.wind>0?ease(1-m.wind/m.delay):0;contact=m.dash>0?1:curve(t-(m.struck??-1e5),50,350);
  let force=contact-anticipation,thrust=['charge','rush','leap','twice'].includes(m.skill),aim=['kite','double','fan','fire'].includes(m.skill);
  let direction=king?-1:1;
  pose=anticipation||contact?m.skill:'idle';torso+=direction*(thrust?15:9)*force;head+=7*force;
  arm+=(aim?11:26)*force;elbow-=14*force;wrist+=30*force;off-=17*force;wing-=force*tune.wings;cape+=force*tune.cloak;drop=4*anticipation;dive=direction*(thrust?5:2)*contact
 }
 if(king&&[2,4,6,8].includes(m.id))drop+=Math.sin(t*.004)*4-4;
 let lift=m.lift||0,air=clamp(lift/45,0,1);
 let ankle=(x)=>Math.max(0,x)*speed*24+air*20;
 let front=Math.cos(gait),stride=(king?10:15)*walk;
 return {pose:comboPose||pose,contact,anticipation,drop:drop-2.3*Math.abs(walk)-lift,dive,
  angle:{body:torso,head,lower:arm*.72,jaw:arm*.56,upper:arm,fore:elbow,blade:wrist,arm2:off,cloth:cape,wing,wing2:-wing*.69,tip:wing*.45,tip2:-wing*.38,tail:-cape+beat*5,
  thigh:stride-air*25,shin:ankle(front),foot:-ankle(front)*.7-stride*.48,thigh2:-stride+air*26,shin2:ankle(-front),foot2:-ankle(-front)*.7+stride*.48,back:-stride-air*12,back2:stride+air*13,knee:-ankle(-front)*.77,knee2:-ankle(front)*.77}}
}

module.exports={ALLOWED,BOSSES,COMBO_NAMES,DEFAULT,ELITE_SKILLS,FAMILY_SKILLS,FIELD_H,FIELD_W,FORGE_COST,GIFTS,H,LEGACY,LOOT_ODDS,LOOT_RADIUS,MOB_COUNT,MODES,SKILL_TITLES,TAU,TEAM17,TYPES,VARIANTS,W,advance,arrive,aspects,bossCounter,bossHP,cadence,casting,checkSave,chooseSkill,clamp,compareItem,count,creaturePose,curve,damage,difficultyHP,difficultyScale,dist,drop,ease,ends,enemy,enter,equip,event,execute,expandMap,forge,formationRole,fresh,grab,harm,heroCrew,impact,inkCrew,inside,inventory,kitStats,lang17,levelStats,lootChance,lootDrops,lootGrab,lootKinds,lootRoll,mobAttack,mobCrew,mobInfo,mobMove,monsterSilhouettes,motionCrew,motionOffsets,motionTimes,move,newKit,noOffsets,paceCrew,patrol,patterns,phase,phrases17,player,poseFrame,posing,preparePack,progression,rad,reborn,record,refreshLevel,register17,relicId,relicNames,revive,royalCrew,safeDropPos,seedRand,shards,special,spells,stamp,strike,tick,tr,unequip,upgrade,upgradeCost,validKit,validLoot,validateWorld,volley,zone};
