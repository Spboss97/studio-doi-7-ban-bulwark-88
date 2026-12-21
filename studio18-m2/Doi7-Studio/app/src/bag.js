function itemLore(d){
 let a=d.G04,b=d.S04,q=d.G05,f=d.S05;
 return [
 'Người thợ săn từng giương cung trước con hươu trắng. '+(a.hunter==='mercy'?'Thấy nó che cho một chú nai non, ông hạ tay.':'Ông nhớ lời thề với người giữ rừng và hạ tay.')+' Sáng sau, bên bậc cửa nhà ông có một nhánh gạc buộc chỉ đỏ.',
 'Giữa chuyến đò cuối, ông lão nghe '+(a.boat==='child'?'tiếng trẻ con khóc':'bài hát ru của người vợ quá cố')+' dưới đáy hồ. Ông cắm cây lao xuống để giữ thuyền. Khi kéo lên, đầu lao mắc một tấm vé mang tên Elen.',
 'Trước '+(a.mason==='siege'?'ngày thành bị vây':'đêm lính gác mở cổng cho quân thù')+', bác thợ nề giấu thanh kiếm trong bức tường mới trát. Mỗi khi quân địch đến gần, đá kêu lách cách như răng người sợ rét.',
 'Người thợ lặn cắt lưới để cứu '+(a.diver==='sister'?'em gái bị kéo xuống hồ':'viên ngọc cuối cùng của tộc rắn')+'. Con rắn để lại một chiếc nanh. Về sau lưỡi dao ấy cắt được mọi dây trói, trừ sợi chỉ cổ tay Elen.',
 'Thầy chép sách đốt '+(a.scribe==='tax'?'sổ thuế của sáu làng đói':'danh sách những đứa trẻ bị gọi tên')+'. Trước lúc bị bắt, thầy dùng ngòi bút rạch một lối thoát lên da trống. Hôm sau cả tu viện nghe thấy tiếng chân bỏ trốn.',
 (f.c6==='bard'?'Người hát rong cuối cùng':'Người thợ dệt câm')+' nhặt một ngôi sao chết trên đỉnh đèo. Khi mũi thương chạm tuyết, Cai nghe thấy khúc ru mà nữ vương đã quên.',
 (f.c7==='son'?'Con trai người thợ rèn':'Cậu học việc nhỏ tuổi')+' làm ra cây búa này từ mảnh chuông nứt. Nhát đầu gọi sét. Nhát thứ hai làm lộ một cái tên giấu dưới đáy đe.',
 (f.c8==='scout'?'Người trinh sát':'Hoàng tử lưu vong')+' gửi một chiếc lông quạ về báo thành thất thủ. Khi thư đến nơi, thời gian đã trôi qua tám mùa lúa. Chỉ còn lưỡi kiếm đen nhánh giữ nguyên lời nhắn.',
 (f.c9==='baker'?'Bà thợ bánh':'Thầy thuốc của làng')+' moi chiếc răng gãy khỏi hàm rồng. Con rồng gục bên lò suốt mùa đông, sưởi ấm cho những gia đình mà nhà vua bỏ lại.',
 (f.c10==='guard'?'Người gác cửa phòng ngai':'Đứa trẻ mồ côi dưới chân thành')+' nhặt kiếm sau trận Camlann. Trên chuôi kiếm là mười ô trống. Khi Cai cầm lên, ô cuối cùng hiện ra nét chữ của em gái.',
 'Elen ép chiếc lá này giữa hai trang kinh trước khi trốn đi. '+(q.c1==='trail'?'Gân lá vẽ lại đường mòn dẫn khỏi nghĩa địa.':'Mặt sau in dấu bếp lửa nhà hai anh em.'),
 'Chín đêm liền người đàn bà đốt đèn bên bến. Đêm thứ mười, ngọn lửa tự tắt, trên kính đọng lại '+(q.c2==='farewell'?'hai chữ từ biệt của đứa con.':'lời hứa đứa con sẽ về.'),
 'Người lính già mang khiên che cho toán trẻ qua cổng. Trên mặt khiên còn in '+(q.c3==='wall'?'từng viên gạch của bức tường đã đổ lên lưng ông.':'chiếc chìa khóa ông nắm đến tận phút cuối.'),
 'Cô bé lặn xuống giữa đêm, úp vỏ ốc vào tai anh. '+(q.c4==='breath'?'Từ đó chiếc vỏ giữ lại một hơi thở để trả cho người sắp chìm.':'Ánh trăng từ mặt hồ còn rọi tới tận đáy vỏ.'),
 'Ấn này từng đóng lên lệnh xử tội cả làng. '+(q.c5==='fire'?'Khi bức lệnh cháy, sáp đỏ chảy thành tên người ra lệnh.':'Mực trên dấu niêm còn in vân tay người ra lệnh.'),
 'Nữ vương từng đóng băng khu vườn để giữ '+(b.ice==='seed'?'hạt giống cuối cùng của mẹ':'bông hồng trên mộ mẹ')+'. Giờ bông hoa nằm trong lòng bàn tay Cai. Cánh thứ sáu vừa hé mở.',
 'Thợ rèn giấu '+(b.iron==='tear'?'giọt lệ cuối cùng của mình':'tia lửa đầu tiên của lò')+' vào ngón áp út. Chiếc găng vẫn gõ ba lần lên đe mỗi khi có người gọi tên học trò cũ.',
 'Con quạ trộm '+(b.crow==='seal'?'ấn của quan nhiếp chính':'lá thư mật gửi hoàng hậu')+' rồi chôn xuống mộ chủ. Chỉ khi bẻ chiếc trâm, người ta mới biết ai đã đổi lệnh rút quân.',
 'Trong thư viện cháy rụi, rồng lấy cánh che '+(b.ash==='nest'?'một ổ trứng nhỏ':'quyển sách chép tên dân làng')+'. Khi tro nguội, một quả trứng đỏ rực lăn tới chân Cai. Bên trong có tiếng lật trang.',
 'Vua đập vỡ vương miện khi không còn nhớ '+(b.lost==='face'?'gương mặt của con mình':'khúc hát của con mình')+'. Hai nửa ghép lại vừa khít. Riêng chỗ khắc tên đứa trẻ vẫn còn hở.',
 'Mảnh chuông đầu tiên rơi xuống giếng làng. Mỗi đứa trẻ kéo nước lên đều nghe một nốt nhạc khác nhau. Cai ghép những nốt ấy thành nhịp thở khi luyện thương.',
 'Sau đêm Camlann, đá trên đường hành quân nóng lên như than. Người thợ rèn mài chúng thành bụi và nhận ra trong mỗi hạt đều có một chòm sao.'
 ]
}
const bonus=['Tăng 0,10 giây bất tử khi lướt','Sóng xóa đạn trong bán kính 360','Thêm 17% sát thương đánh thường vào trùm','Giảm thời gian trúng độc làm chậm còn 0,45 giây','Thuốc hồi thêm 25 máu','Sóng hồi nhanh hơn 22%','Sóng tăng 23% sát thương','Lướt hồi sớm hơn 0,24 giây','Giảm 25% sát thương từ đạn','Giảm 18% sát thương khi vua thi triển tuyệt chiêu'];
function lootLine(){
 let id=relicId(e.def.id);
 return '<div class="find"><small>Đã nhặt · 1 mảnh chuông · 1 quặng sao</small>'+(id>=0?'<strong>✦ '+relicNames[id]+' · '+(state.kit.slots.includes(id)?'Đang dùng':'Mở túi để trang bị')+'</strong>':'')+'</div>'
}
// Inventory actions are delegated through the existing modal. Only an
// explicit transaction mutates the kit. Browsing never rewrites a save.
if(typeof register17==='function')register17({
 'Đá kinh nghiệm':'XP orb','Thảo dược':'Herb','Điểm kỹ năng':'Skill points','Tỉ lệ rơi':'Drop rates','Điểm còn lại':'Points left','Tăng sức mạnh':'Train',
 'Mỗi quái chỉ rơi thưởng ngẫu nhiên lần đầu bị hạ. Hai cơ hội độc lập.':'Each monster rolls these drops independently on its first defeat only.',
 'Hồi 4% máu':'Restore 4% HP','Mảnh chuông và quặng sao dùng để rèn.':'Bell shards and star ore are used for forging.',
 'Đủ điểm':'Available','Sát thương':'Damage','Thời gian né':'Dodge duration','Máu hồi':'HP restored','Mảnh chuông dùng để rèn di vật.':'Bell shards are used to forge relics.',
 'Mỗi 68 XP nhận 1 điểm kỹ năng, tối đa 196 điểm. Mỗi bậc tốn 1 điểm.':'Earn 1 skill point per 68 XP, up to 196 points. Each rank costs 1 point.',
 'Cấp':'Level','Di vật':'Relics','Kho di vật':'Relic vault','Trang bị của Cai':"Cai’s loadout",'Gắn lên người':'Equip',
 'Tất cả':'All','Đã sở hữu':'Owned','Hiện tất cả':'Show all','Bậc rèn':'Forge tier','Sở hữu trước':'Owned first',
 'Kho báu':'Treasury','Dấu ấn chương':'Chapter set','Hiệu ứng bộ':'Set effect','Bỏ trang bị':'Unequip',
 'Tháo bỏ':'Remove','Đang mặc':'Worn','Tìm tại ải':'Found on map','Từ ấn thứ':'From seal',
 'Đã mang':'Equipped','Chưa nhặt':'Not collected','Vũ khí':'Weapon','Hộ phù':'Charm','Vật liệu':'Materials',
 'Đổi thứ tự':'Change order','Tấn công':'Attack','Giảm sát thương':'Damage reduction','Đang đeo':'Equipped',
 'Không có vật phẩm phù hợp.':'No matching items.','Túi và kỹ năng':'Inventory and skills',
 'Kỹ năng':'Skills','Đủ bộ':'Full set','Chọn vật phẩm':'Select item','Bậc':'Tier',
 'Thay đổi khi tháo':'After removing','Thay đổi khi trang bị':'After equipping','Đã rèn tối đa':'Fully forged','Rèn':'Forge',
 'Tăng bậc':'Upgrade','Cấp tối đa':'Max rank','Chưa đủ vật liệu':'Not enough materials',
 'Xác nhận nâng cấp':'Confirm upgrade','Xác nhận rèn':'Confirm forging','Đồng ý':'Confirm','Quay lại':'Back','Tiêu hao':'Cost',
 'Đã rèn':'Forged','Đã nâng kỹ năng':'Skill upgraded','Đã tháo':'Unequipped',
 'Sức mạnh của bộ':'Set bonus','Sóng mạnh hơn 15% và hồi sớm 12%':'Bellwave gains 15% power and recharges 12% faster',
 'Khiên':'Shield','Né đòn':'Dodge','Hồi máu':'Healing','Công':'Attack','Lực sóng':'Wave power',
 'Mỗi bậc':'Per rank','Chọn để xem chi tiết':'Choose an item to inspect','Tăng sát thương':'Damage boost',
 'Mỗi ải':'Every map','Phá ấn thứ':'Break seal','Cộng thêm':'Extra','khi đấu với':'against',
 'Dùng nâng kỹ năng và rèn di vật.':'Used to improve skills and forge relics.',
 'Dùng rèn vũ khí và hộ phù.':'Used to forge weapons and charms.',
 'Đến gần để nhặt hoặc phá đủ 132 ấn.':'Approach to collect or break all 132 seals.',
 'Bậc tiếp theo':'Next tier','Rèn tới bậc':'Forge to tier','Đang có':'Owned','Mảnh ghép':'Set pieces',
 'Ô vũ khí':'Weapon slot','Ô hộ phù':'Charm slot','Chưa trang bị':'Unequipped',
 'Dùng phím mũi tên để chọn đồ.':'Use the arrow keys to browse.',
 'Chưa có vật liệu':'No materials yet','Thứ tự chương':'Chapter order','Cặp di vật':'Relic pair',
 'Tìm mảnh còn lại':'See matching piece','Đầu tiên':'First','Kỹ năng chiến đấu':'Combat skills',
 'Đang dùng':'Equipped','Khi đủ bộ':'When paired','Đang hoạt động':'Active',
 'Phần thưởng mỗi ải':'Map reward','Thương cũ':'Old spear','Cùng chương':'Same chapter',
 'Khi đối đầu':'When facing','Hồi phục':'Healing','Phòng thủ':'Defense','Tấn công thường':'Normal attack'
});
Object.assign(iconPaths,{
 anvil:'M2 6h10v2h10c-1 4-4 5-8 5v3l4 3v2H5v-2l4-3v-3L2 9zM7 3h7M7 3l1 3',
 amulet:'M3 2c1 5 3 7 7 9m11-9c-1 5-3 7-7 9M12 8l6 6-6 8-6-8zM12 12l2 2-2 3-2-3z',
 locked:'M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3M12 14v3',
 shelves:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
 sort:'M4 5h15M4 10h11M4 15h7M19 11v10m-4-4 4 4 4-4',
 equip:'M2 5l6-3q4 6 8 0l6 3-2 6-3-1v11H7V10l-3 1zM9 13l2 2 4-5',
 shield:'M4 5l8-3 8 3v8q-2 6-8 9-6-3-8-9zM12 2v20',
 pair:'M10 4H6L2 12l4 8h4m4-16h4l4 8-4 8h-4M7 12h10',
 shard:'M2 14l4-9 8-3 7 6-2 9-8 5zM6 5l4 6 11-3M2 14l8-3 1 11'
});
let bagId=-1,armory17={cat:0,owned:false,sort:0,ask:null};
const bagTitle=i=>i<20?relicNames[i]:shards[i-20];
const bagSkills=['Thương','Sóng chuông','Lướt','Thuốc'];
function bagPic(i,n=100){
 return '<canvas width="'+n+'" height="'+n+'" data-treasure="'+i+'" aria-hidden="true"></canvas>'
}
function bagDrawIcon(canvas){
 let id=+canvas.dataset.treasure,c=canvas.getContext('2d'),s=canvas.width;
 c.save();
 if(id<20){relicIcon(c,id,s/2,s/2,s*.9);c.restore();return}
 c.scale(s/100,s/100);
 const facet=(points,fill)=>{
  c.beginPath();for(let i=0;i<points.length;i+=2)c.lineTo(points[i],points[i+1]);
  c.closePath();c.fillStyle=fill;c.fill();c.lineWidth=1.3;c.strokeStyle='#ffffff84';c.stroke()
 };
 if(id===20){
  facet([11,70,27,49,35,15,57,11,51,38,66,43,59,56,82,74,39,86],'#178f93');
  facet([11,70,27,49,35,15,44,16,33,58],'#81ffdd');
  facet([33,58,44,16,53,13,49,38,63,44,55,55],'#22c3bf');
  facet([11,70,33,58,55,55,82,74,39,86],'#a8752e');
  facet([11,70,33,58,55,55,62,61,38,66],'#ffdc78');
  facet([22,73,62,61,72,70,39,79],'#503732');
  gem(c,47,45,13,'#fff7b5')
 }else{
  facet([15,70,12,29,39,43,46,84],'#824ecb');
  facet([15,70,12,29,24,55,46,84],'#c89aff');
  facet([30,58,55,7,73,27,59,75,44,88],'#632c97');
  facet([30,58,55,7,57,32,44,88],'#e792f4');
  facet([57,32,73,27,59,75,44,88],'#915ce1');
  facet([55,7,73,27,57,32],'#fff4ed');
  facet([48,89,66,53,88,46,81,76],'#e9a8fe');
  facet([48,89,88,46,81,76],'#8a5bda');gem(c,48,25,14,'#fff')
 }
 gem(c,79,27,8,'#fff8ca');gem(c,22,84,4,'#fff');c.restore()
}
function bagPortrait(canvas,t){
 const g=canvas.getContext('2d'),s=state.kit;
 g.clearRect(0,0,480,340);
 g.save();g.translate(240,177);
 for(let r of [136,146,162]){
  g.beginPath();g.arc(0,0,r,0,TAU);g.strokeStyle='#efd1805f';g.lineWidth=1.3;g.stroke()
 }
 g.rotate(t*.00008);
 for(let j=0;j<40;j++){
  g.rotate(TAU/40);gem(g,0,151,j%5?3:10,j%5?'#c8daa6a9':'#ffcc75');
  if(!(j%5)){g.beginPath();g.moveTo(-7,143);g.lineTo(0,131);g.lineTo(7,143);g.stroke()}
 }
 g.restore();
 g.beginPath();g.ellipse(240,306,137,23,0,0,TAU);g.fillStyle='#040b17c5';g.fill();g.strokeStyle='#e3b67190';g.stroke();
 const hero={strideWeight:0,footPhase:0};
 articulated(g,{world,s:state,hero,age:t},hero,0,225,309,247,1);
 if(s.slots[1]>=0){
  let y=151+Math.sin(t*.003)*6;
  g.beginPath();g.arc(380,y,34,0,TAU);g.fillStyle='#082030bc';g.fill();g.strokeStyle='#f5d487';g.lineWidth=2;g.stroke();
  relicIcon(g,s.slots[1],380,y,58)
 }
}
function bagList(){
 const {cat,owned,sort}=armory17,v=inventory(state),f=state.kit.forge;
 let list=cat===3?[20,21]:Array.from({length:20},(_,i)=>i).filter(i=>!cat||(cat===1?i<10:i>=10));
 if(owned)list=list.filter(i=>i<20?v.ids.includes(i):i===20?v.blue>0:v.pink>0);
 const base=i=>i%10*2+Math.floor(i/10);
 if(cat!==3)list.sort((a,b)=>(sort===1?f[b]-f[a]:sort===2?Number(v.ids.includes(b))-Number(v.ids.includes(a)):0)||base(a)-base(b));
 return list
}
function bagSlot(j){
 let id=state.kit.slots[j],type=j?'Ô hộ phù':'Ô vũ khí',text=id<0?(j?'Chưa trang bị':'Thương cũ'):bagTitle(id);
 return btn('slot'+j,(id<0?icon(j?'amulet':'attack'):bagPic(id))+'<small>'+text+'</small>','gear-slot'+(id<0?' empty':''),false,type+' · '+text)
}
function bagSelection(v){
 let a=armory17,items=bagList(),k=state.kit;
 let tabs=['Tất cả','Vũ khí','Hộ phù','Vật liệu'].map((n,i)=>btn('category'+i,icon(['shelves','sword','amulet','shard'][i])+'<span>'+n+'</span>',i===a.cat?'active':'',false,n)).join('');
 let cells=items.map(j=>{
  let own=j<20?v.ids.includes(j):j===20?v.blue:v.pink;
  const badge=k.slots.includes(j)?'<em>✓</em>':!own?icon('locked'):'';
  let rank=(j<20&&k.forge[j])?'+'+k.forge[j]:j===20?v.blue:j===21?v.pink:'';
  return btn(j<20?'item'+j:'mat'+j,bagPic(j,144)+badge+(rank?'<b>'+rank+'</b>':''),'gear-cell'+(j===bagId?' active':'')+(!own?' locked':''),false,bagTitle(j)+(own?'':' · Chưa nhặt'))
 }).join('');
 return '<div class="gear-tabs">'+tabs+'</div><div class="gear-filter">'+btn('bag-filter',icon('bag')+(a.owned?'Đã sở hữu':'Hiện tất cả'),a.owned?'active':'')+btn('bag-sort',icon('sort')+['Thứ tự chương','Bậc rèn','Sở hữu trước'][a.sort],'',a.cat===3,'Đổi thứ tự')+'</div><div class="items">'+(cells||'<small>Không có vật phẩm phù hợp.</small>')+'</div>'
}
function bagRank(){
 return progression(state)
}
function bagAcademy(p){
 const d=world.design,steps=[d.G01.blade,d.G01.wave,d.S01.dodge,d.G01.heal];
 return '<div class="academy"><div class="gear-section">Kỹ năng chiến đấu <b>'+p.points+' · Điểm còn lại</b></div><small>Mỗi 68 XP nhận 1 điểm kỹ năng, tối đa 196 điểm. Mỗi bậc tốn 1 điểm.</small>'+
 bagSkills.map((label,j)=>{
  const rank=state.kit.rank[j],cost=Math.min(5,p.points,50-rank),unit=['%','%',' ms',' HP'][j];
  const value=n=>'+'+Number((((n-1)*5/49)*steps[j]).toFixed(2))+unit;
  let next=rank===50?value(rank)+' · MAX':value(rank)+' → '+value(rank+1);
  return '<div class="skill">'+icon(['attack','wave','roll','flask'][j])+'<div><b>'+label+' · '+rank+'/50</b>'+
  '<i><em style="width:'+rank*2+'%"></em></i><small>'+['Sát thương','Lực sóng','Thời gian né','Máu hồi'][j]+' · '+next+'</small></div>'+
  btn('learn'+j,rank===50?'MAX':'+1','',cost<1,'Tăng bậc · '+label+' +1')+
  btn('learn5-'+j,'+'+(cost>1?cost:5),'',cost<2,'Tăng bậc · '+label+' +'+(cost>1?cost:5)+' · '+value(rank)+' → '+value(rank+cost))+'</div>'
 }).join('')+bagDrops()+'</div>'
}
function bagDrops(){
 return '<div class="gear-drop"><div class="gear-section">Tỉ lệ rơi</div><div><b>✧ '+LOOT_ODDS.orb+'% · Đá kinh nghiệm</b><span>+1 XP</span></div><div><b>❧ '+LOOT_ODDS.herb+'% · Thảo dược</b><span>Hồi 4% máu</span></div><small>Mỗi quái chỉ rơi thưởng ngẫu nhiên lần đầu bị hạ. Hai cơ hội độc lập.</small></div>'
}
function bagDetail(i,v){
 if(i<0)return '<div class="gear-empty">'+icon('bag')+'<p>Không có vật phẩm phù hợp.</p>'+btn('bag-reset','Hiện tất cả')+'</div>';
 const d=world.design,c=i%10+1,material=i>=20,weapon=i<10,other=weapon?i+10:i-10,k=state.kit;
 let info=compareItem(e,i),l=k.forge[i]||0,has=k.slots.includes(i),where=(c-1)*10+(weapon?1:5);
 const tag=material?'Vật liệu':(weapon?'Vũ khí':'Hộ phù')+' · Chương '+pad(c)+' · '+(info?'Rèn '+l+'/3':'Chưa nhặt');
 const art='<div class="gear-object">'+bagPic(i,280)+'</div><div class="brow">'+tag+'</div><h3>'+bagTitle(i)+'</h3>';
 const lore='<p class="gear-lore">'+itemLore(d)[i]+'</p>';
 if(material)return art+'<p>'+(i===20?'Mảnh chuông dùng để rèn di vật.':'Dùng rèn vũ khí và hộ phù.')+'</p><div class="gear-where">Mỗi ải · Phá ấn thứ '+(i===20?2:7)+'</div><small>Đến gần để nhặt hoặc phá đủ 132 ấn.</small>'+lore;
 const trait=weapon?'Tấn công thường +'+(5+3*l)+'% · +8% (Chương '+c+')':'Giảm sát thương '+(4+2*l)+'% · +'+d.S01.ward+'% khi đấu với '+BOSSES[c-1];
 const stats=st=>Number((100*(weapon?st.blade-1:st.armor)).toFixed(2))+'%';
 let html=art+'<div class="gear-trait">'+trait+'</div>';
 if(info){
  let change=has?info.without:info.after;
  let current=info.currentId<0?'Chưa trang bị':bagTitle(info.currentId);
  html+='<div class="gear-comparison"><small>'+current+'</small><div>'+(has?'Thay đổi khi tháo':'Thay đổi khi trang bị')+'<b>'+stats(info.now)+' → '+stats(change)+'</b></div></div>';
  if(armory17.ask===i)html+='<div class="gear-prompt" role="alert"><b>Xác nhận rèn · '+l+' → '+(l+1)+'</b><small>'+stats(info.after)+' → '+stats(info.upgraded)+'</small><div>Tiêu hao '+bagPic(20,64)+info.blue+bagPic(21,64)+info.pink+'</div><div>'+btn('bag-no','Quay lại')+btn('bag-yes','Đồng ý','gold')+'</div></div>';
  else html+='<div class="gear-actions">'+btn(has?'unequip':'equip',icon(has?'close':'equip')+(has?'Tháo bỏ':'Trang bị'),has?'':'gold')+
  btn('forge',icon('anvil')+(l===3?'MAX':'Rèn '+bagPic(20,60)+info.blue+bagPic(21,60)+info.pink),'',!info.canForge,l>=3?'Đã rèn tối đa':info.canForge?'Rèn':'Chưa đủ vật liệu')+'</div>'
 }
 html+='<div class="gear-where">Tìm tại ải '+pad(where)+' · Phá ấn thứ 4</div>';
 html+=btn('bag-pair',bagPic(other,80)+'<span><b>'+bagTitle(other)+'</b><small>Khi đủ bộ · '+bonus[c-1]+'</small></span>'+icon('next'),'gear-pair',false,'Tìm mảnh còn lại');
 return html+lore
}
function bagHero(p){
 let stats=kitStats(e),b=e.def.chapter;
 return '<aside class="gear-hero"><div class="gear-section">Cai <b>Cấp '+p.level+' / 50</b></div><div class="gear-xp"><div style="width:'+(p.next?100*p.into/p.next:100)+'%"></div></div><small class="gear-rank">'+(p.next?p.into+' / '+p.next+' XP':'MAX')+' · '+p.points+' Điểm kỹ năng</small>'+
 '<canvas id="bag-cai" width="480" height="340" aria-label="Trang bị của Cai"></canvas><div class="gear-slots">'+bagSlot(0)+bagSlot(1)+'</div>'+
 '<div class="gear-stats"><div>'+icon('attack')+'Tấn công <b>+'+Number((100*(stats.blade-1)).toFixed(2))+'%</b></div><div>'+icon('shield')+'Giảm sát thương <b>'+Math.round(100*stats.armor)+'%</b></div></div>'+
 '<div class="gear-set '+(stats.link?'linked':'')+'">'+icon('pair')+'<span>'+(stats.link?'Cộng hưởng · Sóng mạnh hơn 15% và hồi sớm 12%':'Cặp di vật · Chương '+b+'<br>Ải '+pad((b-1)*10+1)+' + Ải '+pad((b-1)*10+5))+'</span></div></aside>'
}
function bag(id=null){
 const v=inventory(state),p=bagRank();
 if(id===null)armory17={cat:0,owned:false,sort:0,ask:null,tab:0};
 bagId=id??v.ids.at(-1)??0;
 const a=armory17,stock=btn('item20',bagPic(20,88)+v.blue+'<span> Mảnh chuông</span>','jade',false,'Mảnh chuông')+btn('item21',bagPic(21,88)+v.pink+'<span> Quặng sao</span>','orchid',false,'Quặng sao');
 let top='<div class="gear-top"><div>'+btn('bag-items',icon('bag')+'Kho di vật',a.tab?'':'active')+btn('bag-skills',icon('wave')+'Kỹ năng <b>'+p.points+'</b>',a.tab?'active':'')+'</div><div class="stock">'+stock+'</div></div>';
 let shelf='<section class="gear-main"><div class="gear-section">Di vật <b>'+v.ids.length+' / 20</b></div>'+bagSelection(v)+'<small class="gear-tip">Dùng phím mũi tên để chọn đồ.</small></section><article class="gear-detail">'+bagDetail(bagId,v)+'</article>';
 show('bag','Túi và kỹ năng',top+'<div class="gear-body">'+bagHero(p)+(a.tab?bagAcademy(p):shelf)+'</div>',true,true,'AVALON  /  Chương '+pad(e.def.chapter)+'  /  Ải '+pad(e.def.id));
 panel.classList.add('armory');
 panel.querySelectorAll('[data-treasure]').forEach(bagDrawIcon);
 const canvas=$('#bag-cai');let last=-1;
 function animate(t){
  if(!canvas.isConnected||modal!=='bag')return;
  if(t-last>48){bagPortrait(canvas,t);last=t}
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches)requestAnimationFrame(animate)
 }
 bagPortrait(canvas,performance.now());requestAnimationFrame(animate)
}
function bagAct(a){
 const ui=armory17,old=bagId,top=panel.scrollTop;
 let id=old,mut=false,select=false;
 if(a==='bag-yes'){
  if(ui.ask!==id||!compareItem(e,id)?.canForge)return;
  mut=forge(e,id)
 }else if(a==='bag-no'){}
 else if(a==='bag-skills'||a==='bag-items')ui.tab=Number(a==='bag-skills');
 else if(a==='bag-filter'){ui.owned=!ui.owned;select=true}
 else if(a==='bag-sort')ui.sort=(ui.sort+1)%3;
 else if(a.startsWith('category')){ui.cat=+a.slice(8);select=true}
 else if(a==='bag-reset'){ui.owned=false;ui.cat=0;select=true}
 else if(a.startsWith('slot')){
  let j=+a.slice(4);ui.tab=0;ui.owned=false;ui.cat=j+1;id=state.kit.slots[j];select=true
 }else if(a==='bag-pair'){ui.cat=0;ui.owned=false;id+=id<10?10:-10}
 else if(a.startsWith('item')||a.startsWith('mat')){
  id=+a.replace(/\D/g,'');ui.tab=0;
  if(id>=20){ui.cat=3;ui.owned=false}
 }else if(a.startsWith('learn')){
  const j=+a.at(-1);mut=upgrade(e,j,a.startsWith('learn5-')?5:1)
 }else if(a==='equip')mut=equip(e,id);
 else if(a==='unequip'&&id>=0&&id<20)mut=unequip(e,Number(id>=10));
 else if(a==='forge'){if(!compareItem(e,id)?.canForge)return}
 else return;
 ui.ask=a==='forge'?id:null;
 if(select){let list=bagList();if(!list.includes(id))id=list[0]??-1}
 if(mut){tone(550);save();updateHud();drawArena(e)}
 bag(id);panel.scrollTop=top;
 const target=ui.ask!==null?'bag-no':a==='equip'?'unequip':a==='unequip'?'equip':a;
 panel.querySelector('[data-a="'+target+'"]')?.focus({preventScroll:true});
 if(matchMedia('(max-width:720px)').matches){
  if(a.startsWith('item')||a.startsWith('mat')||a==='forge'||a==='bag-pair'||a.startsWith('slot'))panel.querySelector('.gear-detail')?.scrollIntoView({block:'nearest'});
  if(a.startsWith('bag-s')||a==='bag-items')panel.scrollTop=0
 }
}
document.addEventListener('keydown',ev=>{
 if(modal!=='bag'||ev.altKey||ev.ctrlKey||ev.metaKey)return;
 if(ev.code==='Escape'&&armory17.ask!==null){ev.preventDefault();return bagAct('bag-no')}
 if(ev.code==='KeyI'){ev.preventDefault();return act('close')}
 if(ev.code==='Digit1'||ev.code==='Digit2'){ev.preventDefault();return bagAct(ev.code==='Digit1'?'bag-items':'bag-skills')}
 if(armory17.tab||!ev.key.startsWith('Arrow'))return;
 let step={ArrowLeft:-1,ArrowRight:1,ArrowUp:-5,ArrowDown:5}[ev.key],list=bagList();
 if(step&&list.length){ev.preventDefault();bagAct('item'+list[clamp(list.indexOf(bagId)+step,0,list.length-1)])}
});
// A private rehearsal uses the game combat clock, poses and actual skill events.
// No campaign slots are read or written in this view.
let demo=null;
function studio(id=1,pick=0,slow=demo?.slow||false,debug=demo?.debug||false){
 let s=fresh();s.open=id*10;
 let r=record(s,s.open);r.first=132;r.seen.fill(true);r.xp=lootDrops(s,s.open,r,world).orb;r.bonus=[];r.taken=3;r.dead.fill(1000);
 let duel=enter(world,s,s.open,1000),m=duel.boss;
 Object.assign(m,{x:699,y:388,casts:pick,cool:0,aim:Math.PI});
 Object.assign(duel.hero,{x:435,y:382,ifr:30000,face:1});
 duel.fx=[];duel.blocks=[];terrain=null;special(duel,m);
 let a=patterns(duel,id);
 let list=BOSSES.map((n,i)=>btn('show'+(i+1),unit(13+i,125),id===i+1?'active':'',false,n)).join('');
 let buttons=a.map((v,j)=>btn('cast'+j,v[1],pick===j?'active':'')).join('');
 show('studio',BOSSES[id-1],'<div class="reel">'+list+'</div><div class="stage"><canvas width="1024" height="436" id="demo"></canvas><span id="stageText"></span></div><div class="stances">'+buttons+btn('slow',slow?'× 0,35':'× 1',slow?'active':'')+btn('bones',debug?'Ẩn xương':'Hiện xương',debug?'active':'')+'</div><p class="hint">'+a[pick][2]+'</p>',true,true,'Diễn tập  /  Chương '+pad(id)+'  /  10');
 demo={duel,id,pick,slow,debug,c:$('#demo').getContext('2d'),last:performance.now(),duration:m.cast.duration};
 animateStudio(demo.last)
}
function studioAct(a){
 let {id,pick,slow,debug}=demo;
 if(a.startsWith('show'))return studio(+a.slice(4),0);
 if(a.startsWith('cast'))return studio(id,+a.slice(4));
 if(a==='slow'||a==='bones'){
  if(a==='slow')demo.slow=!slow;else demo.debug=!debug;
  let b=panel.querySelector('[data-a='+a+']');b.classList.toggle('active');b.textContent=tr(a==='slow'?(slow?'× 1':'× 0,35'):(debug?'Hiện xương':'Ẩn xương'))
 }
}
function animateStudio(t){
 let q=demo;if(!q)return;
 let g=q.duel,b=g.boss,dt=clamp(t-q.last,0,50)*(q.slow?.35:1);q.last=t;
 if(g.age>q.duration+450){
  b.x=699;b.y=388;b.travel=b.footPhase=b.lastTravel=b.strideWeight=0;b.walk=undefined;b.aim=Math.PI;b.casts=q.pick;b.trail=[];b.wind=b.dash=b.lift=b.seq=b.moves=0;
  g.zones=[];g.shot=[];g.fx=[];g.age=0;g.now=1000;g.hero.hurtAt=-10000;g.hero.ifr=30000;special(g,b)
 }
 let ms=dt;
 while(ms>0){let z=Math.min(ms,16);tick(g,z,{},g.now+z);ms-=z}
 let old=bonesOn;bonesOn=q.debug;drawArena(g);bonesOn=old;
 let w=708,h=w*436/1024,center=clamp(565+(b.x-699)*.55,w/2,W-w/2);
 q.c.drawImage(cvs,center-w/2,b.y-218-(b.lift||0)*.65,w,h,0,0,1024,436);
 let desc=b.cast?(b.cast.t<b.cast.warn*.7?'Lấy đà':b.cast.t<b.cast.warn+140?'Ra đòn':'Thu thế'):'Hồi sức';
 let shade=clamp((g.age-q.duration-130)/315,0,1);
 if(shade>0){q.c.fillStyle='rgba(6,14,27,'+shade+')';q.c.fillRect(0,0,1024,436)}
 $('#stageText').textContent=tr(desc+(q.debug?'  ·  '+rigs[b.kind+1].parts.length+' khớp':''))
}

