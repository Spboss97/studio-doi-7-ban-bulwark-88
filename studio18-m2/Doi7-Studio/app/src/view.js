const $=q=>document.querySelector(q),home=$('#home'),play=$('#play'),panel=$('#panel');
const iconPaths={
 exit:'M14 4H4v16h10M10 12h12M17 7l5 5-5 5',settings:'M3 6h12m4 0h2M3 12h3m4 0h11M3 18h8m4 0h6M15 4h4v4h-4zM6 10h4v4H6zM11 16h4v4h-4z',
 sword:'M2 22l5-5m-3-3 6 6m-4-4L18 4l4-2-2 5L9 18m1-6 6-6',
 fire:'M12 21C2 21 2 11 7 7c0 3 1 3 2 4 3-3 4-6 3-10 6 3 10 11 7 16-1 3-4 4-7 4ZM9 20c-2-4 2-4 3-7 2 2 5 5 2 7',
 mask:'M2 6l6 2 4-4 4 4 6-2-2 10-8 5-8-5zM6 11l3 2m9-2-3 2m-3 2v2',
 scroll:'M5 17V4q0-3 4-2h10q4 0 3 5h-5V5q0-3 2-3m-2 5v12q0 3-4 3H5q-4 0-3-5h10q-1 5 3 5M8 7h6M8 11h5',
 export:'M12 2v14l-5-5m5 5 5-5M3 16v5h18v-5',
 bag:'M7 7V5a5 4 0 0 1 10 0v2M5 7h14l2 14H3zM7 12h10M10 12v3h4v-3',
 crest:'M12 2 7 7l1 6 4 9 4-9 1-6zM8 12 3 8 1 3m5 7L1 9m15 3 5-4 2-5m-5 7 5-1M9 8l3 5 3-5M4 4l1-3m15 3-1-3',
 on:'M2 9h5l5-5v16l-5-5H2zM15 8q5 4 0 8m3-11q8 7 0 14',
 off:'M2 9h5l5-5v16l-5-5H2zM16 9l6 6m0-6-6 6',
 help:'M12 2a10 10 0 1 1-.1 0zM8.5 8a3.6 3.6 0 1 1 5.5 3.3Q12 12 12 14m0 3v.6',
 pause:'M6 4h3v16H6zM15 4h3v16h-3z',next:'M3 12h17m-7-7 7 7-7 7',
 close:'M5 5l14 14M5 19 19 5',journal:'M12 5Q6 1 2 4v15q4-3 10 1 6-4 10-1V4q-4-3-10 1v15',
 book:'M12 9c-2-5-8-6-10-6l2 6-2 4 5 2-1 4 6 3 6-3-1-4 5-2-2-4 2-6q-8 1-10 6zM7 11l2 2m8-2-2 2m-4 4h2',
 attack:'M3 21 17 7m-3 3 1-6 7-2-2 7-6 1M3 16l5 5',
 wave:'M12 2l2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5zM4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2',
 roll:'M1 10h9l-4-6 16 8-16 8 4-6H4M1 18h2',
 flask:'M8 3h8m-7 0v6a7 7 0 1 0 6 0V3m-9 11q3-2 6 0t6 0',save:'M3 3h15l3 3v15H3zM7 3v6h9V3M7 21v-8h10v8',
 upload:'M12 17V3m-5 5 5-5 5 5M3 14v7h18v-7'
};
function icon(n){return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+iconPaths[n]+'"/></svg>'}
function btn(a,text,cl='',disabled=false,title=''){return '<button type="button" data-a="'+a+'" class="'+cl+'" '+(title?'aria-label="'+title+'" title="'+title+'"':'')+(disabled?' disabled':'')+'>'+text+'</button>'}
const tool=(a,n,label)=>btn(a,icon(n),'icon',false,label);
const unit=(k,w=136)=>'<canvas width="'+w+'" height="'+w+'" data-unit="'+k+'"></canvas>';
const pad=n=>String(n).padStart(2,'0');
const audio=()=>tool('sound',sound?'on':'off',sound?'Tắt tiếng':'Bật tiếng');
function local(k){try{return localStorage.getItem(k)}catch{return null}}
let storing=true;
function keep(k,v){try{localStorage.setItem(k,v);return true}catch{storing=false;return false}}
let world=DEFAULT,story,source,slot,state=null,e=null,mode='title',keys={},holds=new Set(),pointer=null,sound=local('av17.sound')==='1',ac=null,prev=0,nextHud=0,choice=-1,gift=0,finish='',noticeUntil=0,modal='',pending=null;
const fieldKey='av17.world',settingsKey='av17.config';
const levels17={easy:'Dễ',normal:'Thường',hard:'Khó'};
const options17={effects:true,minimap:true,damage:true,auto:true,volume:65,bones:false};
try{
 const stored=JSON.parse(local(settingsKey));
 for(const k in options17)if(typeof stored?.[k]===typeof options17[k])options17[k]=stored[k];
 if(!Number.isInteger(options17.volume)||options17.volume<0||options17.volume>100)options17.volume=65
}catch{}
let auto=options17.auto,difficultyPick='normal';
function displayOptions(){return options17}
function persistOptions(){
 options17.auto=auto;options17.bones=bonesOn;
 keep('av17.sound',sound?'1':'0');keep(settingsKey,JSON.stringify(options17));
 document.documentElement.classList.toggle('quiet',!options17.effects)
}
function setWorld(w,from){
 w=validateWorld(w);world=w;source=from;story=saga(w.plan);
 // The same rules imported in another property order should recover the same saves.
 const versionOf=o=>Object.keys(o).sort().map(id=>id+'='+Object.keys(o[id]).sort().map(k=>k+'='+o[id][k]).join(',')).join('/');
 slot='av17.save.'+versionOf(w.plan)+'/'+versionOf(w.design);e=state=null
}
register17({
 "Tắt tiếng": "Mute",
 "Bật tiếng": "Enable sound",
 "Dễ": "Easy",
 "Thường": "Normal",
 "Đóng": "Close",
 "Xem đoạn kết": "View ending",
 "Tiếp tục": "Continue",
 "Đã hoàn thành": "Completed",
 "Ải": "Map",
 "Chơi mới": "New Game",
 "Đội 7": "Team 7",
 "Cách chơi": "How to play",
 "Mười hồi chuông": "The Ten Bells of",
 "Lưu và tải game": "Save & Load",
 "Cài đặt": "Settings",
 "Giới thiệu": "Introduction",
 "Quái vật": "Bestiary",
 "Tuyệt chiêu trùm": "Boss moves",
 "Nguồn và đội ngũ": "Credits & sources",
 "Nạp thế giới": "Load world",
 "Nơi trú ẩn": "Haven",
 "Ánh sáng đầu ngày": "First light",
 "Ưu tiên khám phá và câu chuyện.": "Take in the sights and follow the story.",
 "Người hành hương": "Pilgrim",
 "Phối hợp kỹ năng để sống sót.": "Combine your skills to survive.",
 "Vực không đáy": "The Abyss",
 "Vương miện nguyền rủa": "The Cursed Crown",
 "Địch nguy hiểm hơn. Né đúng nhịp để phản công.": "Foes hit harder. Time your dodge to strike back.",
 "Chọn độ khó": "Choose difficulty",
 "Chơi mới sẽ thay bản tự lưu. Ba ô lưu thủ công vẫn được giữ.": "Starting over replaces your autosave. All three manual saves will be kept.",
 "Bạn vào vai Cai, người lính đi tìm em gái sau trận Camlann.": "Play as Cai, a soldier searching for his sister after the Battle of Camlann.",
 "Trở lại": "Back",
 "Thay tự lưu và chơi": "Replace autosave & play",
 "Bắt đầu": "Start",
 "Chơi mới  /  10 chương": "New Game  /  10 chapters",
 "Trình duyệt không cho lưu ngoài phiên này.": "Your browser cannot save beyond this session.",
 "Hạ 132 quái khác nhau để qua mỗi ải. Trùm đợi ở ải": "Defeat 132 distinct monsters to clear each map. A boss awaits on map",
 "Vào trận": "Enter battle",
 "Chương": "Chapter",
 "Dấu vết tiếp theo": "Next clue",
 "· Hồi đầy máu và thuốc khi qua ải.": "· Health and flasks refill on the next map.",
 "Lưu và về": "Save & return",
 "Túi và kỹ năng": "Inventory and skills",
 "Đến ải": "Go to map",
 "Đã vượt ải": "Cleared map",
 "+10 máu, giảm sát thương": "+10 HP, reduced damage taken",
 "Sóng mạnh hơn, hồi nhanh": "Stronger wave, faster cooldown",
 "Số phận Avalon": "The fate of Avalon",
 "Giữ được lòng tin của cả hai bờ với việc chọn phương án ở bên trái từ 4 đến 6 lần sẽ mở kết thứ ba.": "To unlock the third ending, earn the trust of both shores by choosing the option on the left four to six times.",
 "Chọn một ân huệ": "Choose a blessing",
 "Quyết định của Cai": "Cai’s decision",
 "Túi": "Pack",
 "Khép lại": "Finish",
 "Đã hạ": "Defeated",
 "· Hết chương": "· End of chapter",
 "100 ải · 10 trùm · 13.200 kẻ địch ·": "100 maps · 10 bosses · 13,200 foes ·",
 "lần gục ngã.": "defeats.",
 "Nhật ký": "Journal",
 "Về tiêu đề": "Return to title",
 "Hồi kết · Mười hồi chuông": "Epilogue · The Ten Bells",
 "Rê ngón tay hoặc chuột trên đấu trường để chạy. Bàn phím dùng WASD hoặc các phím mũi tên. Cầm máy ngang để có góc nhìn rộng hơn.": "Drag a finger or mouse across the arena to move. You can also use WASD or the arrow keys. Rotate your device for a wider view.",
 "Đánh": "Attack",
 "bằng phím cách hoặc giữ nút Thương. Nhân vật hướng vào mục tiêu gần nhất. Tự đánh thường được bật sẵn, chạm nút Thương để đổi chế độ.": "with Space or hold Spear. Cai faces the nearest target. Tap Spear to switch automatic attacks on or off.",
 "dội sóng chuông và phá đạn gần.": "casts Bell Wave and clears nearby projectiles.",
 "lướt tránh đòn.": "dashes out of danger.",
 "uống thuốc. Tránh các vòng đỏ và hướng lao.": "uses a flask. Avoid red circles and charge paths.",
 "tạm dừng.": "pauses the game.",
 "mở túi. Đi gần vật phẩm để nhặt. Đồ còn lại tự vào túi khi phá đủ 132 ấn. Thay vũ khí ở ải đầu và hộ phù ở ải thứ 5 mỗi chương để hưởng cộng hưởng. Rèn trang bị bằng mảnh chuông và quặng sao. Mỗi quái hạ lần đầu cho 1 XP. Trùm cho 30 XP. Mỗi 270 XP tăng một cấp nhân vật. Mỗi 68 XP thêm một điểm nâng kỹ năng. Cấp tối đa của nhân vật và từng kỹ năng là 50.": "opens your pack. Move near items to collect them. Remaining loot is gathered when all 132 seals break. Equip the weapon on the first map and the charm on the fifth map of each chapter for a resonance bonus. Forge equipment with bell shards and star ore. Each first kill gives 1 XP. Bosses give 30 XP. Gain a hero level every 270 XP and a skill point every 68 XP. Hero and skill levels cap at 50.",
 "hiện xương của mọi nhân vật.": "reveals character skeletons.",
 "Bản đồ nhỏ": "Minimap",
 "đánh dấu bạn bằng mũi tên trắng, quái cận chiến màu hổ phách, quái tầm xa màu lam, quái hồi sinh màu xám xanh và chiến lợi phẩm bằng hình thoi vàng. Hãy dùng Sổ quái vật để xem từng loài tung chiêu.": "marks Cai with a white arrow. Amber dots indicate melee foes, blue dots ranged foes, and gray-blue dots respawns. Gold diamonds mark loot. Open the Bestiary to see each creature in action.",
 "Hạ mỗi quái một lần để phá ấn. Quái thường trở lại sau 5 phút thực, kể cả khi rời ải. Mỗi ải thứ 10 cần hạ thêm trùm. Từ chương 8, trùm kết giáp sau nhiều đòn thường. Dùng sóng chuông ở gần để phá giáp. Sổ hành trình cho phép quay lại ải cũ.": "Defeat each monster once to break its seal. Regular monsters return after five real minutes, even after you leave. Each tenth map also has a boss. From chapter 8 onward, repeated normal attacks cause bosses to gain armor. Use Bell Wave up close to break it. Revisit unlocked maps from your journal.",
 "Tự lưu các ấn, giờ quái gục, quyết định và chương. Vào lại sẽ bắt đầu trận còn dang dở với đầy máu cả hai bên.": "Autosaves retain seals, respawn times, decisions and chapters. Reloading a battle restores health on both sides.",
 "Đã hiểu": "Got it",
 "Tạm dừng": "Paused",
 "Đã tự lưu tiến độ.": "Progress autosaved.",
 "Không thể tự lưu. Hãy xuất bản lưu ra tệp.": "Autosave failed. Export your progress to a file.",
 "Quái vẫn tính giờ hồi sinh.": "Respawn timers keep running.",
 "ấn": "seals",
 "· Ải": "· Map",
 "Cai · Cấp": "Cai · Lv.",
 "Ấn đã phá": "Seals broken",
 "Túi và kỹ năng · I": "Inventory and skills · I",
 "Thương": "Spear",
 "Lướt": "Dash",
 "Thuốc": "Flask",
 "Quay lại ải": "Return to map",
 "Đang thăm lại ải cũ": "Revisiting a cleared map",
 "Tự đánh": "Auto",
 "Thủ công": "Manual",
 "Nhật ký hành trình": "Travel journal",
 "Đã khép lại cả mười chương.": "All ten chapters are complete.",
 "Chọn ải đã mở để trở lại. Đổi ải sẽ đặt lại máu hai bên.": "Select an unlocked map to return. Changing maps resets health on both sides.",
 "Quái tiếp theo hồi sinh sau": "Next respawn in",
 "Elen để lại một lời nhắn": "Elen leaves a message",
 "Cai tìm thấy một lá thư mang nét chữ của chính mình": "Cai finds a letter in his own handwriting",
 "Merlin giấu một lời tiên tri": "Merlin hides a prophecy",
 "trong hốc sồi": "inside a hollow oak",
 "trên chiếc thuyền bên hồ": "on a boat by the lake",
 "dưới chân tháp chuông": "at the foot of the bell tower",
 "Tiếng chuông đầu tiên vang lên từ lòng đất.": "The first bell rings from beneath the earth.",
 "Một ngọn lửa xanh bùng lên giữa làn nước.": "A blue flame flares on the water.",
 "Bóng Cai rời khỏi mặt đất và bước xuống hồ.": "Cai’s shadow slips free and steps into the lake.",
 "lời thề nhà vua chưa trọn": "the king’s broken vow",
 "một vụ phản bội ở Camlann": "a betrayal at Camlann",
 "bùa chú giam những người chết dưới hồ": "the spell that holds the dead beneath the lake",
 "Tên người bên kia hồ": "A name across the water",
 "“Anh còn nhớ tên em thì hãy theo dấu con hươu trắng.”": "“If you still remember my name, follow the white stag.”",
 "Mỗi hồi chuông, vương quốc lại quên thêm một cái tên.": "With every toll of the bell, the kingdom forgets another name.",
 "Hãy đưa Cai qua mười miền đất để tìm Elen và vén màn bí mật về": "Guide Cai through ten realms to find Elen and unravel the mystery of",
 ". Nhặt di vật để biết những ai từng cầm chúng, rồi quyết định số phận hai bờ sau mỗi trận trùm.": ". Collect relics to learn who once carried them. Decide the fate of both shores after each boss battle.",
 "100 ải · 10 trùm · 3 kết thúc": "100 maps · 10 bosses · 3 endings",
 "Mười hồi chuông Avalon  /  Lời mở đầu": "The Ten Bells of Avalon  /  Prologue",
 "Cảm hứng": "Inspiration",
 "Truyền thuyết Arthur, đảo Avalon và trận Camlann. Cai và Elen cùng các di vật trong hành trình này thuộc câu chuyện hư cấu của trò chơi.": "Arthurian legend, the Isle of Avalon and the Battle of Camlann. The story of Cai, Elen and the relics in this game is fictional.",
 "Reader A và B dùng Qwen3 và Granite. GameDev dùng Qwen2.5 Coder. Hai cặp phụ trách truyện dùng SmolLM2 và Qwen2.5. Nhóm hình ảnh dùng Qwen3 VL. QA dùng Qwen3. Mỗi cặp gồm một hồ sơ chính và một bản sao.": "Readers A and B use Qwen3 and Granite. GameDev uses Qwen2.5 Coder. Two story pairs use SmolLM2 and Qwen2.5. The art team uses Qwen3 VL. QA uses Qwen3. Each pair consists of a primary profile and a copy.",
 "Lập trình và kiểm thử": "Development & testing",
 "Các trợ lý lập trình của Codex tích hợp chiến đấu, chuyển động, giao diện và bản dựng. Đội kế thừa dữ liệu, luật chơi và hình ảnh của Avalon 16.": "Codex coding assistants integrated combat, animation, the interface and the build. The team used data, game rules and artwork from Avalon 16.",
 "Hồ sơ chuyên môn": "Role profiles",
 "Ba vai trò H10, N11 và B12 dựa trên thư viện msitarzewski/agency-agents trên GitHub, giấy phép MIT, © 2025 AgentLand Contributors. Công cụ kiểm tra ngoài trò chơi gồm Playwright, Babel, axe-core và pixelmatch.": "Roles H10, N11 and B12 draw on msitarzewski/agency-agents on GitHub, MIT license, © 2025 AgentLand Contributors. External test tools include Playwright, Babel, axe-core and pixelmatch.",
 "Hình nền và nhân vật được tạo bằng công cụ tạo ảnh của OpenAI. Khung xương và hiệu ứng dựng trong Canvas. Âm thanh tổng hợp trực tiếp bằng Web Audio.": "OpenAI image generation tools created the backgrounds and characters. Canvas renders skeletons and effects. Web Audio synthesizes sound in real time.",
 "Thế giới đang dùng ·": "Current world ·",
 "Dùng thế giới gốc": "Use original world",
 "Avalon  /  Phiên bản 17": "Avalon  /  Version 17",
 "Tự đánh thường": "Auto attack",
 "Hiệu ứng trang trí": "Visual effects",
 "Số sát thương": "Damage numbers",
 "Khung xương · V": "Skeletons · V",
 "Bật": "On",
 "Tắt": "Off",
 "Âm lượng": "Volume",
 "Tùy chỉnh  /  Lưu trên máy": "Preferences  /  Saved locally",
 "Thay đổi có hiệu lực ngay. Độ khó được chọn khi chơi mới.": "Changes take effect immediately. Choose difficulty when starting a new game.",
 "Trình duyệt chưa cho phép lưu các thay đổi trên máy.": "Your browser cannot save these changes locally.",
 "Hồi kết ·": "Ending ·",
 "/132 ấn ·": "/132 seals ·",
 "Lưu": "Save",
 "Lưu vào ô": "Save to slot",
 "Tải": "Load",
 "bản tự lưu": "autosave",
 "Xuất tệp": "Export",
 "tự lưu": "autosave",
 "Ô lưu": "Save slot",
 "Tự lưu": "Autosave",
 "Dữ liệu không hợp lệ": "Invalid save",
 "Chưa có bản lưu": "Empty slot",
 "Bạn có thể xuất bản lưu ra tệp để mang sang máy khác. Tải lại sẽ hồi đầy máu cả hai bên và giữ các ấn đã phá.": "Export a save to move it to another device. Loading restores health on both sides and keeps broken seals.",
 "Bộ nhớ trình duyệt chưa sẵn sàng. Hãy xuất tiến độ ra tệp trước khi rời game.": "Browser storage is unavailable. Export your progress before leaving.",
 "Nhập bản lưu": "Import save",
 "Bản lưu không hợp lệ hoặc thuộc thế giới khác.": "Invalid save or wrong world.",
 "Tiếp tục từ bản lưu?": "Continue from this save?",
 "Tiến độ này sẽ thay bản tự lưu. Các ô lưu thủ công vẫn được giữ.": "This will replace your autosave. All manual saves will be kept.",
 "Hủy": "Cancel",
 "Tải bản lưu": "Load save",
 "Biên niên  /  Tải game": "Chronicle  /  Load game",
 "Chưa thể lưu tiến độ này.": "Unable to save progress.",
 "Đã lưu tiến độ vào ô": "Progress saved to slot",
 "Không thể ghi vào ô này. Hãy xuất tiến độ ra tệp.": "Unable to write to this slot. Export your progress to a file.",
 "Ghi đè ô lưu": "Overwrite slot",
 "Bản lưu cũ trong ô này sẽ bị thay thế.": "This will replace the existing save in this slot.",
 "Ghi đè": "Overwrite",
 "Không tìm thấy bản lưu.": "Save not found.",
 "Không thể nhập. Hãy chọn tệp lưu Avalon 17 của thế giới đang dùng.": "Import failed. Choose an Avalon 17 save file for the current world.",
 "Tầm xa": "Ranged",
 "Cận chiến": "Melee",
 "Đội tuần thành": "City Watch",
 "Hội Thề": "Order of the Oath",
 "Hội Thợ Săn": "Hunters’ Guild",
 "Chúng ta canh giữ màn đêm.": "We stand watch through the night.",
 "Vì những người còn lại trong thành.": "For those who remain in the city.",
 "Đừng để đồng đội bị lãng quên.": "Let no comrade be forgotten.",
 "Di chuyển": "Move",
 "Hiện xương": "Show bones",
 "Mười người giữ chuông": "Ten bell keepers",
 "Sổ quái vật": "Bestiary",
 "12 loài  /  11 biến thể mỗi loài  /  132 quái mỗi ải": "12 families  /  11 variants each  /  132 foes per map",
 "Ẩn xương": "Hide bones",
 "Bản thử đám mây": "Cloud preview",
 "Dữ liệu đã nạp · Đội 7": "Imported world · Team 7",
 "Đã nạp thế giới": "World loaded",
 "Đã kiểm tra 100 ải, 13.200 quái và 10 trùm. Chỉ sử dụng dữ liệu. Chương trình không thực thi mã trong tệp.": "Verified 100 maps, 13,200 monsters and 10 bosses. The game reads only data and never runs code from this file.",
 "Không nạp được": "Unable to load",
 "Hãy chọn đúng tệp THE-GIOI.json từ gói Đội 7 bản 15, 16 hoặc 17. Thế giới đang dùng được giữ nguyên.": "Choose THE-GIOI.json from a Team 7 package, version 15, 16 or 17. Your current world is unchanged.",
 "Đã hiện xương": "Skeletons visible",
 "Đã ẩn xương": "Skeletons hidden",
 "Ngọn đèn đã tắt": "The light fades",
 "Ấn đã phá và đồng hồ hồi sinh vẫn được giữ. Bạn và đối thủ còn sống sẽ hồi đầy máu khi trở lại.": "Broken seals and respawn timers are preserved. You and surviving foes return to full health when you retry.",
 "Thử lại": "Retry",
 "· Đã gục ngã": "· Fallen",
 "Không thể tải trò chơi. Hãy kiểm tra bản tải xuống.": "Unable to load the game. Please check the downloaded file.",
 "Khó": "Hard",
 "Biên niên Avalon": "Avalon Chronicles",
 "Biên niên": "Chronicle",
 "Lính gác tháp": "Tower Guard",
 "+1,9 công": "+1.9 attack",
 "Hành trình": "Journal",
 "Sóng chuông": "Bell Wave",
 "Giáp": "Armor",
 "Chuông": "Bell",
 "giây.": "seconds.",
 "Tranh và âm thanh": "Art & sound",
 "Âm thanh": "Sound",
 "Xong": "Done",
 "ô ": "slot ",
 "Tung chiêu": "Attack",
 "máu": "HP",
 "Ngôn ngữ": "Language",
 "Chọn chương": "Select chapter",
 "Chọn biến thể": "Select variant",
 "Trình đơn chính": "Main menu",
 "Chuyển động quái vật": "Monster animations",
 "Thiết lập": "Settings",
 "Đấu trường. Kéo trên sàn hoặc dùng WASD để di chuyển.": "Arena. Drag or use WASD to move.",
 "Đang thắp đèn ở Avalon…": "Lighting the lamps of Avalon…",
 "Lưu game": "Save Game",
 "Thoát game": "Exit game",
 "Thoát ngay": "Exit now",
 "Đóng thẻ": "Close tab",
 "Tiếp tục chơi": "Resume",
 "Thoát trò chơi?": "Exit the game?",
 "Quay lại": "Back",
 "Không thể lưu tiến độ trên máy. Hãy xuất tệp trong mục Lưu game trước khi thoát.": "Cannot save on this device. Export your progress under Save Game before leaving.",
 "Tiến độ đã được lưu. Bạn có muốn đóng thẻ trò chơi?": "Progress saved. Close this game tab?",
 "Rời trận?": "Leave battle?",
 "Rời trận": "Leave battle",
 "Lấy đà": "Wind-up",
 "Ra đòn": "Strike",
 "Thu thế": "Follow-through",
 "Hồi sức": "Recover",
 "khớp": "joints",
 "Diễn tập": "Rehearsal",
 "× 0,35": "× 0.35",
 "Đội 7 · Bản dựng tại máy": "Team 7 · Local build",
 "Quay lại menu": "Back to menu",
 "Tiếp tục hành trình": "Resume",
 "Đã gục ngã": "Fallen",
 "Mở menu": "Open menu",
 "Mở menu · Esc": "Open menu · Esc",
 "Cuộn để xem thêm": "Scroll to view more"
});
function localize17(root){
 if(lang17!=='en')return;
 const walk=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
 let node;
 while((node=walk.nextNode())){
  if(node.parentElement.closest('[data-bilingual]'))continue;
  const value=tr(node.data);
  if(node.data!==value)node.data=value
 }
 for(const item of root.querySelectorAll('[aria-label],[title]')){
  for(const k of ['title','aria-label'])if(item.hasAttribute(k))item.setAttribute(k,tr(item.getAttribute(k)))
 }
}
function locale17(lang){
 lang17=lang==='en'?'en':'vi';
 document.documentElement.lang=lang17;
 document.title=lang17==='en'?'The Ten Bells of Avalon • Relics and Oaths • Team 7':'Mười hồi chuông Avalon • Di vật và lời thề • Đội 7';
 $('#arena').setAttribute('aria-label',tr('Đấu trường. Kéo trên sàn hoặc dùng WASD để di chuyển.'))
}
locale17(local('av17.language'));localize17(home);
let bagFromPause17=false;
function exit17(toTitle=false){
 const saved=save();
 if(toTitle&&saved)return splash();
 const detail=saved?'Tiến độ đã được lưu. Bạn có muốn đóng thẻ trò chơi?':'Không thể lưu tiến độ trên máy. Hãy xuất tệp trong mục Lưu game trước khi thoát.';
 show(toTitle?'leave':'exit',toTitle?'Rời trận?':'Thoát trò chơi?','<p>'+detail+'</p>'+actions(btn('close','Hủy'),btn('saves',icon('save')+' Lưu game'),btn(toTitle?'leave-now':'exit-now',toTitle?'Rời trận':'Thoát ngay','gold')),true,false,'Avalon  /  Menu')
}
function tryExit17(){
 // Only a second explicit click can close this tab. Browsers may reject a close request.
 const vi='<p lang="vi">Nếu thẻ này vẫn mở, hãy dùng nút × trên thẻ, nhấn Ctrl + W hoặc đóng thẻ trong trình duyệt trên điện thoại.</p>';
 const en='<p lang="en">If this tab stays open, select × on the tab, press Ctrl + W or close the tab in your mobile browser.</p>';
 show('blocked','Đóng thẻ','<div data-bilingual>'+(lang17==='vi'?vi+en:en+vi)+'</div>'+actions(btn('close','Quay lại menu'),btn('saves','Lưu game'),btn('title','Về tiêu đề','gold')),true,false,'Avalon  /  Menu');
 try{window.close()}catch{}
}

function slotKey(id){return id?slot+'.manual'+id:slot}
function readEntry(id){
 try{
  const data=JSON.parse(local(slotKey(id)));
  if(data?.format==='avalon-save-17'&&data.world===slot&&Number.isSafeInteger(data.when)&&data.when>0&&data.when<8640000000000000&&checkSave(data.state,world))return data
 }catch{}
 return null
}
function oldState(){return readEntry(0)?.state||null}
function snapshot(s){return {format:'avalon-save-17',when:Date.now(),world:slot,state:s}}
function save(){
 if(!e||mode!=='play')return false;
 const ok=keep(slotKey(0),JSON.stringify(snapshot(state)));
 e.dirty=false;storing=ok;
 return ok
}
function tone(n=320,d=.2){
 if(!sound)return;
 try{ac??=new (window.AudioContext||window.webkitAudioContext)();if(ac.state==='suspended')ac.resume();
 const o=ac.createOscillator(),g=ac.createGain();o.connect(g);g.connect(ac.destination);o.type='sine';o.frequency.value=n;
 g.gain.setValueAtTime(.0001+.06*options17.volume/100,ac.currentTime);g.gain.exponentialRampToValueAtTime(.0001,ac.currentTime+d);o.start();o.stop(ac.currentTime+d)
 }catch{}
}
function chime(){[330,494,659].forEach((v,i)=>setTimeout(()=>tone(v,1.5),i*120))}
function sparkle(){return '<div class="sparks">'+Array.from({length:40},(_,i)=>'<i style="top:'+(i*37%103)+'%;left:'+(i*23%100)+'%;animation-delay:-'+(i%9)+'.'+(i%7)+'s"></i>').join('')+'</div>'}
function unkey(){release();keys={};holds.clear();pointer=null;$('#stick').hidden=true}
function closePanel(){if(panel.open)panel.close();modal='';unkey();prev=performance.now()}
function show(kind,title,body,allow=true,wide=false,tag='Biên niên Avalon'){
 modal=kind;unkey();panel.className=wide?'wide':'';
 panel.innerHTML='<div class="nav"><span class="brow">'+tag+'</span>'+(allow?btn('close',icon('close'),'close',false,'Đóng'):'')+'</div><h2 id="panel-title">'+title+'</h2>'+body;
 localize17(panel);if(!panel.open)panel.showModal();panel.scrollTop=0;tokens()
}
function actions(...s){return '<div class="actions">'+s.join('')+'</div>'}
function splash(){
 closePanel();mode='title';play.hidden=true;home.hidden=false;let resume=oldState();
 const main=resume?['resume',resume.ending?'Xem đoạn kết':'Tiếp tục',resume.ending?'Đã hoàn thành':('Ải '+pad(resume.at)+' · '+levels17[resume.difficulty])]:['start','Chơi mới',''];
 const item=(a,n,title)=>btn(a,icon(n)+'<span>'+title+'</span>'+icon('next'),'menu-row');
 home.innerHTML='<section class="splash">'+sparkle()+
 '<header class="top"><div class="crest">'+icon('crest')+' Đội 7</div><div class="tools">'+audio()+tool('help','help','Cách chơi')+'</div></header>'+
 '<div class="portal"><h1><span>Mười hồi chuông</span><strong>Avalon</strong></h1>'+
 '<nav aria-label="Trình đơn chính">'+btn(main[0],icon(resume?'fire':'sword')+'<span>'+main[1]+'</span>'+(main[2]?'<small>'+main[2]+'</small>':'')+icon('next'),'begin')+
 (resume?item('start','sword','Chơi mới'):'')+item('saves','save','Lưu và tải game')+item('settings','settings','Cài đặt')+item('about','journal','Giới thiệu')+'</nav>'+
 '<div class="practice">'+btn('monsters',icon('mask')+' Quái vật')+btn('studio',icon('fire')+' Tuyệt chiêu trùm')+'</div></div>'+
 '<footer><div>'+btn('sources',icon('scroll')+' Nguồn và đội ngũ','link')+btn('import',icon('upload')+' Nạp thế giới','link')+'</div><span>Avalon 17  ·  '+source+'</span></footer></section>';
 localize17(home);window.scrollTo(0,0)
}
function gameStart(s){
 closePanel();state=s;let ending=s.ending;s.ending='';const next=enter(world,s,s.at,Date.now());s.ending=ending;go(next,!!ending)
}
function start(level='normal'){
 difficultyPick=level;
 let old=oldState();
 const options=[
 ['easy','journal',TEAM17.S05.rookie==='haven'?'Nơi trú ẩn':'Ánh sáng đầu ngày','Ưu tiên khám phá và câu chuyện.'],
 ['normal','sword',TEAM17.S05.veteran==='pilgrim'?'Người hành hương':'Lính gác tháp','Phối hợp kỹ năng để sống sót.'],
 ['hard','fire',TEAM17.S05.master==='abyss'?'Vực không đáy':'Vương miện nguyền rủa','Địch nguy hiểm hơn. Né đúng nhịp để phản công.']
 ];
 const list=options.map(([id,k,t,h])=>btn(id,icon(k)+'<span><b>'+levels17[id]+' · '+t+'</b><small>'+h+'</small></span><i aria-hidden="true">'+(id===level?'✓':'')+'</i>','challenge'+(level===id?' active':''))).join('');
 show('new','Chọn độ khó','<div class="levels">'+list+'</div><p class="hint">'+(old?'Chơi mới sẽ thay bản tự lưu. Ba ô lưu thủ công vẫn được giữ.':'Bạn vào vai Cai, người lính đi tìm em gái sau trận Camlann.')+'</p>'+actions(btn('close','Trở lại'),btn('confirm',old?'Thay tự lưu và chơi':'Bắt đầu '+icon('next'),'gold')),true,false,'Chơi mới  /  10 chương')
}
function go(next,ended=false){
 closePanel();home.hidden=true;play.hidden=false;mode='play';e=next;terrain=null;noticeUntil=0;$('#flash').textContent='';
 save();buildHud();drawArena(e);window.scrollTo(0,0);
 if(ended||state.ending){e.mode='end';return endingPage()}
 if(e.mode==='reward')reward();
 else if(e.def.beat===1&&state.at===state.open&&count(e.rec.first)===0)chapterCard();
 else if(!storing)toast('Trình duyệt không cho lưu ngoài phiên này.')
}
function chapterCard(){
 const ch=story[e.def.chapter-1],i=e.def.chapter-1;
 const lead=i?story[i-1].echoes[state.answers[i-1]]:'';
 show('chapter',ch.name,'<div class="enc">'+unit(13+i,154)+'<div>'+(lead?'<small>'+lead+'</small>':'')+'<p class="quote">'+ch.opening+'</p></div></div><div class="label">Ải '+pad(e.def.id)+' · '+ch.beats[0][0]+'</div><p>'+ch.beats[0][1]+'</p><small>Hạ 132 quái khác nhau để qua mỗi ải. Trùm đợi ở ải '+(i+1)*10+'.</small>'+actions(btn('guide','Cách chơi'),btn('fight','Vào trận '+icon('next'),'gold')),false,false,'Chương '+pad(i+1)+' / 10')
}
function reward(){
 choice=-1;gift=0;finish='';
 let n=state.at,c=story[e.def.chapter-1],b=c.beats[e.def.beat-1];chime();
 if(n%10===0)return decisions();
 show('clear',b[0],'<p class="quote">'+b[1]+'</p><div class="label">Dấu vết tiếp theo</div><p>'+c.beats[e.def.beat][0]+' · Hồi đầy máu và thuốc khi qua ải.</p>'+lootLine()+actions(btn('title','Lưu và về'),btn('bag','Túi và kỹ năng'),btn('next','Đến ải '+(n+1)+' '+icon('next'),'gold')),false,false,'Đã vượt ải '+pad(n)+' · 132 / 132')
}
function decisions(){
 const c=story[e.def.chapter-1];let final=state.at===100;
 let choices=c.options.map((t,k)=>btn('pick'+k,t,choice===k?'active':'')).join('');
 let gifts=GIFTS.map((t,k)=>btn('gift'+k,t+'<small>'+['+1,9 công','+10 máu, giảm sát thương','Sóng mạnh hơn, hồi nhanh'][k]+'</small>',gift===k?'active':'')).join('');
 let list=final&&choice>=0?ends({answers:state.answers.concat(choice)}):[];
 let part=final?'<div class="label">Số phận Avalon</div><div class="pick">'+list.map(k=>btn('end-'+k,finaleNames[k],finish===k?'active':'')).join('')+'</div><small>Giữ được lòng tin của cả hai bờ với việc chọn phương án ở bên trái từ 4 đến 6 lần sẽ mở kết thứ ba.</small>':'<div class="label">Chọn một ân huệ</div><div class="pick gifts">'+gifts+'</div>';
 show('reward',c.name,'<div class="enc">'+unit(12+e.def.chapter,112)+'<p class="quote">'+c.reveal+'</p></div><div class="label">Quyết định của Cai</div><div class="pick">'+choices+'</div>'+(choice>=0?'<p>'+c.echoes[choice]+'</p>':'')+part+actions(btn('title','Lưu và về'),btn('bag','Túi'),btn('next',final?'Khép lại':'Chương '+(e.def.chapter+1)+' '+icon('next'),'gold',choice<0||final&&!finish)),false,false,'Đã hạ '+c.boss+' · Hết chương '+e.def.chapter)
}
function endingPage(){
 show('end',finaleNames[state.ending],'<div class="enc">'+unit(23,130)+'<p class="quote">'+lastWords(world.plan,state.ending)+'</p></div><p>100 ải · 10 trùm · 13.200 kẻ địch · '+state.deaths+' lần gục ngã.</p>'+actions(btn('journal','Nhật ký'),btn('title','Về tiêu đề','gold')),false,false,'Hồi kết · Mười hồi chuông')
}
function help(from){
 let t='<p>Rê ngón tay hoặc chuột trên đấu trường để chạy. Bàn phím dùng WASD hoặc các phím mũi tên. Cầm máy ngang để có góc nhìn rộng hơn.</p><p><b>Đánh</b> bằng phím cách hoặc giữ nút Thương. Nhân vật hướng vào mục tiêu gần nhất. Tự đánh thường được bật sẵn, chạm nút Thương để đổi chế độ.</p><p><b>Q</b> dội sóng chuông và phá đạn gần. <b>Shift</b> lướt tránh đòn. <b>F</b> uống thuốc. Tránh các vòng đỏ và hướng lao. <b>Esc</b> tạm dừng.</p><p><b>I</b> mở túi. Đi gần vật phẩm để nhặt. Đồ còn lại tự vào túi khi phá đủ 132 ấn. Thay vũ khí ở ải đầu và hộ phù ở ải thứ 5 mỗi chương để hưởng cộng hưởng. Rèn trang bị bằng mảnh chuông và quặng sao. Mỗi quái hạ lần đầu cho 1 XP. Trùm cho 30 XP. Mỗi 270 XP tăng một cấp nhân vật. Mỗi 68 XP thêm một điểm nâng kỹ năng. Cấp tối đa của nhân vật và từng kỹ năng là 50. <b>V</b> hiện xương của mọi nhân vật.</p><p><b>Bản đồ nhỏ</b> đánh dấu bạn bằng mũi tên trắng, quái cận chiến màu hổ phách, quái tầm xa màu lam, quái hồi sinh màu xám xanh và chiến lợi phẩm bằng hình thoi vàng. Hãy dùng Sổ quái vật để xem từng loài tung chiêu.</p><p>Hạ mỗi quái một lần để phá ấn. Quái thường trở lại sau 5 phút thực, kể cả khi rời ải. Mỗi ải thứ 10 cần hạ thêm trùm. Từ chương 8, trùm kết giáp sau nhiều đòn thường. Dùng sóng chuông ở gần để phá giáp. Sổ hành trình cho phép quay lại ải cũ.</p><p>Khi bạn hạ một quái lần đầu, đá kinh nghiệm có 12% cơ hội rơi và thảo dược có 5%. Hai tỉ lệ này độc lập. Nhặt đá để nhận thêm 1 XP hoặc thảo dược để hồi 4% máu. Đến trong phạm vi 85 px để nhặt hoặc phá đủ 132 ấn để thu tất cả. Quái hồi sinh không rơi thêm đồ.</p><p>Tự lưu các ấn, giờ quái gục, quyết định và chương. Vào lại sẽ bắt đầu trận còn dang dở với đầy máu cả hai bên.</p>';
 show('help','Cách chơi',t+actions(btn(from?'return':'close','Đã hiểu','gold')), !from)
}
function pause(){
 save();
 const summary=story[e.def.chapter-1].beats[e.def.beat-1];
 const item=(a,k,t)=>btn(a,icon(k)+'<span>'+t+'</span>',a==='exit'?'danger':'');
 const menu='<div class="break-menu">'+item('saves','save','Lưu game')+item('settings','settings','Cài đặt')+item('bag','bag','Túi và kỹ năng')+item('help','help','Cách chơi')+item('title','crest','Về tiêu đề')+item('exit','exit','Thoát game')+'</div>';
 const hint=(storing?'Đã tự lưu tiến độ.':'Không thể tự lưu. Hãy xuất bản lưu ra tệp.')+' Quái vẫn tính giờ hồi sinh.';
 show('pause','Tạm dừng','<p class="break-note">'+summary[0]+' · '+summary[1]+'</p>'+menu+'<p class="hint">'+hint+'</p>'+actions(btn('close','Tiếp tục chơi '+icon('next'),'gold')),true,false,'Ải '+pad(state.at)+'  /  '+levels17[state.difficulty]+'  /  '+count(e.rec.first)+' ấn')
}
function buildHud(){
 let d=e.def,c=story[d.chapter-1],b=c.beats[d.beat-1];
 $('#hud').innerHTML='<div><div class="brow">Chương '+pad(d.chapter)+' · Ải '+pad(d.id)+'</div><h3>'+b[0]+'</h3></div><div class="bars"><div class="labels"><b>Cai · Cấp <span id="hero-level"></span>/50</b><span id="life"></span></div><div class="meter"><i id="hp"></i></div></div><div class="count"><b id="tally"></b><small>Ấn đã phá</small></div><div class="tools">'+tool('bag','bag','Túi và kỹ năng · I')+tool('journal','journal','Hành trình')+tool('best','book','Quái vật')+audio()+btn('pause',icon('pause')+'Menu','menu-button',false,'Mở menu · Esc')+'</div>';
 const action=(a,v)=>btn(a,icon(a)+'<span>'+v+'<small id="cd-'+a+'"></small></span>');
 $('#base').innerHTML='<div class="story"><div class="brow">'+c.name+'</div>'+b[1]+'</div><div class="controls">'+action('attack','Thương')+action('wave','Sóng chuông')+action('roll','Lướt')+action('flask','Thuốc')+'</div>';
 if(d.id<state.open)$('#base .story').innerHTML=btn('back','Quay lại ải '+state.open,'gold')+' <small> Đang thăm lại ải cũ</small>';
 localize17($('#hud'));localize17($('#base'));updateHud()
}
function updateHud(){
 let h=e.hero;
 $('#hero-level').textContent=h.level;$('#life').textContent=h.hp+' / '+h.max;$('#hp').style.width=(100*h.hp/h.max)+'%';$('#tally').textContent=count(e.rec.first)+' / 132';
 const cd=(v,k)=>v>0?(v/1000).toFixed(1)+' s':k;
 $('#cd-attack').textContent=tr(auto?'Tự đánh':'Thủ công');$('#cd-wave').textContent=cd(h.wave,'Q');$('#cd-roll').textContent=cd(h.roll,'Shift');$('#cd-flask').textContent='F · '+h.pot+'/2';
 const b=e.boss,bar=$('#bossbar');bar.hidden=!b||!b.hp;
 if(!bar.hidden){bar.innerHTML='<div class="labels"><b>'+BOSSES[b.id-1]+(b.plated?' · Giáp · Q':'')+' · '+b.stage+'/'+e.def.boss.phases+'</b><span>'+b.hp+'/'+b.max+'</span></div>'+(b.cast?'<div class="call">'+b.cast.label+(b.cast.combo?' → '+b.cast.combo:'')+' · '+b.cast.hint+'</div>':'')+'<div class="meter foe"><i style="width:'+100*b.hp/b.max+'%"></i></div>';localize17(bar)}
}

function journal(ch=e.def.chapter){
 const c=story[ch-1],f=10*(ch-1),end=!!state.ending;
 const sel='<select aria-label="Chọn chương" id="jump">'+story.map((entry,i)=>'<option value="'+(i+1)+'" '+(ch===i+1?'selected':'')+(i*10>=state.open?' disabled':'')+'>'+(i+1)+'. '+entry.name+'</option>').join('')+'</select>';
 let path=c.beats.map(([title,v],i)=>btn('travel'+(f+i+1),'<b>'+pad(f+i+1)+'</b> '+title,state.at===f+i+1?'active':'',f+i+1>state.open||end)).join('');
 let log=c.beats.map(([title,v],i)=>f+i+1<=state.open?'<div class="block"><strong>'+pad(f+i+1)+' · '+title+'</strong><p>'+v+'</p></div>':'').join('');
 if(state.answers.length>=ch)log+='<p class="quote">'+c.reveal+' '+c.echoes[state.answers[ch-1]]+'</p>';
 let r=state.history[state.at];let wait=r.dead.filter(v=>v!==null&&v+300000>Date.now());
 show('journal','Nhật ký hành trình',sel+'<p>'+c.opening+'</p><div class="road">'+path+'</div><small>'+(end?'Đã khép lại cả mười chương.':'Chọn ải đã mở để trở lại. Đổi ải sẽ đặt lại máu hai bên. '+(wait.length?'Quái tiếp theo hồi sinh sau '+Math.ceil((Math.min(...wait)+300000-Date.now())/1000)+' giây.':''))+'</small><p>Thương '+state.gifts[0]+' · Giáp '+state.gifts[1]+' · Chuông '+state.gifts[2]+'</p>'+log+actions(btn('close','Trở lại','gold')),true,true,'Chương '+pad(ch)+' / 10');
 $('#jump').onchange=ev=>journal(+ev.target.value)
}
function about(){
 const {guide,place}=TEAM17.G04,{omen,cause}=TEAM17.S04;
 const intro={Elen:'Elen để lại một lời nhắn',Cai:'Cai tìm thấy một lá thư mang nét chữ của chính mình',Merlin:'Merlin giấu một lời tiên tri'}[guide];
 const where={oak:'trong hốc sồi',lake:'trên chiếc thuyền bên hồ',tower:'dưới chân tháp chuông'}[place];
 const sign={bell:'Tiếng chuông đầu tiên vang lên từ lòng đất.',flame:'Một ngọn lửa xanh bùng lên giữa làn nước.',shadow:'Bóng Cai rời khỏi mặt đất và bước xuống hồ.'}[omen];
 const cost={vow:'lời thề nhà vua chưa trọn',betrayal:'một vụ phản bội ở Camlann',spell:'bùa chú giam những người chết dưới hồ'}[cause];
 show('about','Tên người bên kia hồ','<div class="enc">'+unit(0,130)+'<p class="quote">“Anh còn nhớ tên em thì hãy theo dấu con hươu trắng.”</p></div><p>'+intro+' '+where+'. '+sign+' Mỗi hồi chuông, vương quốc lại quên thêm một cái tên.</p><p>Hãy đưa Cai qua mười miền đất để tìm Elen và vén màn bí mật về '+cost+'. Nhặt di vật để biết những ai từng cầm chúng, rồi quyết định số phận hai bờ sau mỗi trận trùm.</p><div class="label">100 ải · 10 trùm · 3 kết thúc</div>'+actions(btn('sources','Nguồn và đội ngũ'),btn('start','Chơi mới '+icon('next'),'gold')),true,false,'Mười hồi chuông Avalon  /  Lời mở đầu')
}
function sources(){
 const authors=[
  ['Cảm hứng','Truyền thuyết Arthur, đảo Avalon và trận Camlann. Cai và Elen cùng các di vật trong hành trình này thuộc câu chuyện hư cấu của trò chơi.'],
  ['Đội 7','Reader A và B dùng Qwen3 và Granite. GameDev dùng Qwen2.5 Coder. Hai cặp phụ trách truyện dùng SmolLM2 và Qwen2.5. Nhóm hình ảnh dùng Qwen3 VL. QA dùng Qwen3. Mỗi cặp gồm một hồ sơ chính và một bản sao.'],
  ['Lập trình và kiểm thử','Các trợ lý lập trình của Codex tích hợp chiến đấu, chuyển động, giao diện và bản dựng. Đội kế thừa dữ liệu, luật chơi và hình ảnh của Avalon 16.'],
  ['Hồ sơ chuyên môn','Ba vai trò H10, N11 và B12 dựa trên thư viện msitarzewski/agency-agents trên GitHub, giấy phép MIT, © 2025 AgentLand Contributors. Công cụ kiểm tra ngoài trò chơi gồm Playwright, Babel, axe-core và pixelmatch.'],
  ['Tranh và âm thanh','Hình nền và nhân vật được tạo bằng công cụ tạo ảnh của OpenAI. Khung xương và hiệu ứng dựng trong Canvas. Âm thanh tổng hợp trực tiếp bằng Web Audio.']
 ];
 show('sources','Nguồn và đội ngũ',authors.map(([k,v])=>'<section class="block"><strong>'+k+'</strong><p>'+v+'</p></section>').join('')+'<small>Thế giới đang dùng · '+source+'</small>'+actions(btn('original','Dùng thế giới gốc'),btn('close','Đóng','gold')),true,false,'Avalon  /  Phiên bản 17')
}
function settings(){
 const items=[
  ['sound','Âm thanh',sound],['auto','Tự đánh thường',auto],['minimap','Bản đồ nhỏ',options17.minimap],
  ['effects','Hiệu ứng trang trí',options17.effects],['damage','Số sát thương',options17.damage],['bones','Khung xương · V',bonesOn]
 ];
 const content=items.map(([k,name,on])=>'<button type="button" data-a="'+k+'" role="switch" aria-checked="'+on+'" class="opt"><span>'+name+'</span><b>'+ (on?'Bật':'Tắt')+'</b><i></i></button>').join('');
 show('settings','Cài đặt','<label class="language-choice" for="language">'+icon('book')+' Ngôn ngữ <select id="language" data-bilingual><option lang="vi" value="vi">Tiếng Việt</option><option lang="en" value="en">English</option></select></label><label class="volume" for="volume">'+icon('on')+' Âm lượng <input id="volume" type="range" min="0" max="100" step="1" value="'+options17.volume+'"><output id="gain">'+options17.volume+'%</output></label><div class="options">'+content+'</div><small id="settings-status"></small>'+actions(btn('close','Xong','gold')),true,false,'Tùy chỉnh  /  Lưu trên máy');
 $('#language').value=lang17;
 $('#language').onchange=ev=>{
  const scroll=panel.scrollTop;
  locale17(ev.target.value);keep('av17.language',lang17);
  if(mode==='play'){buildHud();drawArena(e);$('#flash').textContent=''}else splash();
  settings();panel.scrollTop=scroll;$('#language').focus({preventScroll:true})
 };
 $('#volume').oninput=ev=>{options17.volume=+ev.target.value;$('#gain').textContent=options17.volume+'%';persistOptions();showStored()};
 $('#volume').onchange=()=>tone(490);
 showStored()
}
function showStored(){
 $('#settings-status').textContent=tr(storing?'Thay đổi có hiệu lực ngay. Độ khó được chọn khi chơi mới.':'Trình duyệt chưa cho phép lưu các thay đổi trên máy.')
}
function adjust(k){
 const scroll=panel.scrollTop;
 if(k==='sound')sound=!sound;
 else if(k==='auto')auto=!auto;
 else if(k==='bones')bonesOn=!bonesOn;
 else if(['effects','damage','minimap'].includes(k))options17[k]=!options17[k];
 else return;
 persistOptions();tone();
 if(mode==='play'){buildHud();drawArena(e)}else splash();
 settings();panel.scrollTop=scroll;panel.querySelector('[data-a="'+k+'"]').focus({preventScroll:true})
}
function saveCaption(entry){
 const s=entry.state,k=Math.ceil(s.at/10),done=count(s.history[s.at].first);
 const date=new Intl.DateTimeFormat(lang17==='en'?'en-GB':'vi-VN',{day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit'}).format(entry.when);
 return '<strong>'+(s.ending?'Hồi kết · '+finaleNames[s.ending]:'Ải '+pad(s.at)+' · '+story[k-1].beats[(s.at-1)%10][0])+'</strong><small>'+levels17[s.difficulty]+' · '+done+'/132 ấn · '+date+'</small>'
}
function currentEntry(){return mode==='play'&&state?snapshot(state):readEntry(0)}
function saves(msg=''){
 pending=null;
 const live=currentEntry(),sources=[live,readEntry(1),readEntry(2),readEntry(3)];
 const rows=sources.map((entry,i)=>{
  let buttons=(i>0?btn('save'+i,'Lưu','',!live,'Lưu vào ô '+i):'')+(entry?btn('load'+i,'Tải','',false,'Tải '+(i?'ô '+i:'bản tự lưu'))+tool('export'+i,'export','Xuất tệp '+(i?'ô '+i:'tự lưu')):'');
  return '<section class="save-row"><div class="slot-number">'+(i?pad(i):icon('save'))+'</div><div><div class="brow">'+(i?'Ô lưu '+i:'Tự lưu')+'</div>'+(entry?saveCaption(entry):'<strong>'+(i&&local(slotKey(i))?'Dữ liệu không hợp lệ':'Chưa có bản lưu')+'</strong>')+'</div><div class="save-ops">'+buttons+'</div></section>'
 }).join('');
 const hint=storing?'Bạn có thể xuất bản lưu ra tệp để mang sang máy khác. Tải lại sẽ hồi đầy máu cả hai bên và giữ các ấn đã phá.':'Bộ nhớ trình duyệt chưa sẵn sàng. Hãy xuất tiến độ ra tệp trước khi rời game.';
 show('saves','Lưu và tải game','<div class="save-list">'+rows+'</div><p class="slot-hint" role="status">'+(msg||hint)+'</p>'+actions(btn('import-save',icon('upload')+' Nhập bản lưu'),btn('close','Trở lại','gold')),true,true,'Biên niên  /  '+source)
}
function requestRestore(entry){
 if(!entry?.state||!checkSave(entry.state,world)||entry.world!==slot)return saves('Bản lưu không hợp lệ hoặc thuộc thế giới khác.');
 pending=entry;
 show('restore','Tiếp tục từ bản lưu?','<div class="save-summary">'+saveCaption(entry)+'</div><p>Tiến độ này sẽ thay bản tự lưu. Các ô lưu thủ công vẫn được giữ.</p>'+actions(btn('saves','Hủy'),btn('restore','Tải bản lưu','gold')),true,false,'Biên niên  /  Tải game')
}
function writeEntry(id){
 const current=currentEntry();
 if(!current||!checkSave(current.state,world))return saves('Chưa thể lưu tiến độ này.');
 const ok=keep(slotKey(id),JSON.stringify(snapshot(current.state)));
 return saves(ok?'Đã lưu tiến độ vào ô '+id+'.':'Không thể ghi vào ô này. Hãy xuất tiến độ ra tệp.')
}
function slotAct(a){
 const id=+a.at(-1);
 if(a.startsWith('save')){
  if(!currentEntry()||!id)return;
  if(!local(slotKey(id)))return writeEntry(id);
  const prior=readEntry(id);pending=id;
  return show('overwrite','Ghi đè ô lưu '+id+'?',(prior?'<div class="save-summary">'+saveCaption(prior)+'</div>':'')+'<p>Bản lưu cũ trong ô này sẽ bị thay thế.</p>'+actions(btn('saves','Hủy'),btn('overwrite','Ghi đè','gold')))
 }
 const entry=id?readEntry(id):currentEntry();
 if(!entry)return saves('Không tìm thấy bản lưu.');
 if(a.startsWith('load'))return requestRestore(entry);
 let href=URL.createObjectURL(new Blob([JSON.stringify(entry)],{type:'application/json'}));
 let anchor=document.createElement('a');anchor.href=href;anchor.download='Avalon-17-Ai-'+pad(entry.state.at)+'-'+(id||'auto')+'.json';anchor.click();
 setTimeout(()=>URL.revokeObjectURL(href),45000)
}
$('#restore-file').addEventListener('change',async ev=>{
 let f=ev.target.files[0];if(!f)return;ev.target.value='';
 try{
  if(f.size>1800000)throw Error();
  let entry=JSON.parse((await f.text()).replace(/^\uFEFF/,''));
  if(modal!=='saves')return;
  if(entry?.format!=='avalon-save-17'||entry.world!==slot||!Number.isSafeInteger(entry.when)||entry.when<1||entry.when>=8640000000000000||!checkSave(entry.state,world))throw Error();
  requestRestore(entry)
 }catch{if(modal==='saves')saves('Không thể nhập. Hãy chọn tệp lưu Avalon 17 của thế giới đang dùng.')}
});
let preview17=null;
register17({
 'Lần hạ đầu':'First kill',
 'Đá kinh nghiệm':'XP orb',
 'Thảo dược':'Herb',
 'Hồi 4% máu':'Heal 4% HP',
 'Khi bạn hạ một quái lần đầu, đá kinh nghiệm có 12% cơ hội rơi và thảo dược có 5%. Hai tỉ lệ này độc lập. Nhặt đá để nhận thêm 1 XP hoặc thảo dược để hồi 4% máu. Đến trong phạm vi 85 px để nhặt hoặc phá đủ 132 ấn để thu tất cả. Quái hồi sinh không rơi thêm đồ.':'First kills have two independent chances to drop loot. XP orbs have a 12% chance and grant 1 extra XP. Healing herbs have a 5% chance and restore 4% HP. Move within 85 px to collect them or break all 132 seals to gather everything. Respawned foes drop no more loot.',
 'cơ hội độc lập':'independent chances'
});
function bestiary(kind=0,variant=0){
 const info=mobInfo(kind,variant),side=info.ranged?'Tầm xa':'Cận chiến',k=TEAM17.G05;
 const guild={guard:'Đội tuần thành',oath:'Hội Thề',hunter:'Hội Thợ Săn'}[k.faction];
 const motto={night:'Chúng ta canh giữ màn đêm.',kingdom:'Vì những người còn lại trong thành.',memory:'Đừng để đồng đội bị lãng quên.'}[k.slogan];
 const families=TYPES.map((t,i)=>btn('kind'+i,unit(i+1,90),i===kind?'active':'',false,t[0])).join('');
 const choices='<select id="variant" aria-label="Chọn biến thể">'+VARIANTS.map(([name],i)=>'<option value="'+i+'" '+(i===variant?'selected':'')+'>'+pad(i+1)+' · '+name+'</option>').join('')+'</select>';
 const controls=btn('walk-preview','Di chuyển','active')+btn('attack-preview','Tung chiêu')+btn('debug-preview','Hiện xương');
 const chances='<div class="drops17"><small>Lần hạ đầu · cơ hội độc lập</small><span>Đá kinh nghiệm <b>12%</b> · +1 XP</span><span>Thảo dược <b>5%</b> · Hồi 4% máu</span></div>';
 const summary='<div class="samples">'+families+'</div><div class="showcase"><section><canvas id="mob-preview" width="320" height="200" aria-label="Chuyển động quái vật"></canvas><div class="sample-actions">'+controls+'</div></section><section><div class="brow">'+side+' · '+TYPES[kind][0]+'</div><h3>'+info.name+'</h3>'+choices+'<p>'+VARIANTS[variant][1]+'</p><div class="skill-tags">'+info.skills.map(s=>'<b>'+s+'</b>').join('')+'</div>'+chances+'</section></div>';
 const kings=mode==='play'?'<div class="label">Mười người giữ chuông</div><div class="book">'+BOSSES.map((n,i)=>'<div class="entry">'+unit(13+i,128)+'<div><strong>'+n+'</strong><small>Ải '+(i+1)*10+' · '+(state.history[(i+1)*10]?.won?'Đã hạ':bossHP(world,world.maps[i*10+9].boss,state.difficulty)+' máu')+'<br>'+patterns(e,i+1).map(v=>v[1]).join(' · ')+'</small></div></div>').join('')+'</div>':'';
 show('best','Sổ quái vật',summary+'<p class="gallery-motto">'+guild+' · “'+motto+'”</p>'+kings+actions(btn('close','Trở lại','gold')),true,true,'12 loài  /  11 biến thể mỗi loài  /  132 quái mỗi ải');
 preview17={c:$('#mob-preview').getContext('2d'),kind,variant,when:performance.now(),pose:'walk',debug:false};
 $('#variant').onchange=ev=>{
  const {pose,debug}=preview17;bestiary(kind,+ev.target.value);
  if(pose==='attack')previewAct('attack-preview');if(debug)previewAct('debug-preview')
 };
 previewTick(preview17.when)
}
function previewAct(a){
 if(a.startsWith('kind'))return bestiary(+a.slice(4),preview17.variant);
 if(a==='debug-preview'){
  preview17.debug=!preview17.debug;
  let b=panel.querySelector('[data-a="debug-preview"]');b.classList.toggle('active',preview17.debug);b.textContent=tr(preview17.debug?'Ẩn xương':'Hiện xương')
 }else if(a==='attack-preview'||a==='walk-preview'){
  preview17.pose=a.split('-')[0];preview17.when=performance.now();
  panel.querySelectorAll('.sample-actions button:not([data-a="debug-preview"])').forEach(b=>b.classList.toggle('active',b.dataset.a===a))
 }
}
function previewTick(t){
 let p=preview17;
 if(p)drawSample(p.c,world,p.kind,p.variant,Math.max(0,t-p.when),p.pose,p.debug)
}
function toast(s){$('#flash').textContent=tr(s);noticeUntil=performance.now()+2400}
function act(a){
 if(!a)return;
 if(a==='saves')return saves();
 if(a==='settings')return settings();
 if(a==='about')return about();
 if(a==='sources')return sources();
 if(a==='monsters'||a==='best')return bestiary();
 if(modal==='best'&&a!=='close')return previewAct(a);
 if(modal==='settings'&&a!=='close')return adjust(a);
 if(modal==='new'&&Object.hasOwn(levels17,a))return start(a);
 if(modal==='saves'&&/^(save|export|load)[0-3]$/.test(a))return slotAct(a);
 if(modal==='saves'&&a==='import-save')return $('#restore-file').click();
 if(modal==='overwrite'&&a==='overwrite'&&Number.isInteger(pending))return writeEntry(pending);
 if(modal==='restore'&&a==='restore'&&pending?.state){
  const entry=pending;pending=null;return gameStart(entry.state)
 }
 if(a==='studio')return studio(1,0,false,false);
 if(a==='bag'){bagFromPause17=modal==='pause';return bag()}
 if(modal==='bag'&&a!=='close')return bagAct(a);
 if(modal==='studio'&&a!=='close')return studioAct(a);
 if(a==='exit'&&modal==='pause')return exit17();
 if(a==='exit-now'&&modal==='exit')return tryExit17();
 if(a==='leave-now'&&modal==='leave')return splash();
 if(a==='title')return e&&mode==='play'?exit17(true):splash();
 if(a==='help'||a==='guide')return help(a==='guide');
 if(a==='return')return chapterCard();
 if(a==='close'||a==='fight'){
  if(modal==='overwrite'||modal==='restore')return saves();
  if(modal==='bag'&&bagFromPause17){bagFromPause17=false;return pause()}
  if(mode==='play'&&['exit','leave','blocked','settings','saves','help'].includes(modal)){
   if(e.mode==='reward')return state.at%10?reward():decisions();
   if(state?.ending)return endingPage();
   if(e.mode==='dead')return death17();
   return pause()
  }
  if(modal==='bag'&&e.mode==='reward')return state.at%10?reward():decisions();
  if(state?.ending&&modal==='journal')return endingPage();
  closePanel();return
 }
 if(a==='sound'){
  sound=!sound;persistOptions();tone();
  if(mode==='title')splash();else buildHud();return
 }
 if(a==='original'){keep(fieldKey,'');setWorld(DEFAULT,'Bản thử đám mây');splash();return}
 if(a==='import'){$('#import').click();return}
 if(a==='start')return start();
 if(a==='confirm')return gameStart(fresh(difficultyPick));
 if(a==='resume'){const old=oldState();if(old)return gameStart(old);return splash()}
 if(a==='pause')return pause();
 if(a==='journal')return journal();
 if(a==='back')return go(enter(world,state,state.open,Date.now()));
 if(a.startsWith('travel')){
  let n=+a.slice(6);if(n===state.at)return closePanel();
  if(n<=state.open&&!state.ending)return go(enter(world,state,n,Date.now()));return
 }
 if(a==='retry')return go(enter(world,state,state.at,Date.now()));
 if(a.startsWith('pick')){choice=+a.slice(4);finish='';return decisions()}
 if(a.startsWith('gift')){gift=+a.slice(4);return decisions()}
 if(a.startsWith('end-')){finish=a.slice(4);return decisions()}
 if(a==='next'){const next=advance(e,choice,gift,finish,Date.now());return go(next,!!state.ending)}
 if(a==='attack'){auto=!auto;persistOptions();keys.attack=true;updateHud();return}
 if(['flask','roll','wave'].includes(a))keys[a]=true
}
$('#import').addEventListener('change',async ev=>{
 let f=ev.target.files[0];if(!f)return;ev.target.value='';
 try{
  if(f.size>4000000)throw Error('File too large');
  let raw=await f.text(),w=JSON.parse(raw.replace(/^\uFEFF/,''));validateWorld(w);
  const compact=JSON.stringify(w);setWorld(w,'Dữ liệu đã nạp · Đội 7');keep(fieldKey,compact);splash();
  show('loaded','Đã nạp thế giới','<p>Đã kiểm tra 100 ải, 13.200 quái và 10 trùm. Chỉ sử dụng dữ liệu. Chương trình không thực thi mã trong tệp.</p>'+actions(btn('close','Đã hiểu','gold')))
 }catch{show('error','Không nạp được','<p>Hãy chọn đúng tệp THE-GIOI.json từ gói Đội 7 bản 15, 16 hoặc 17. Thế giới đang dùng được giữ nguyên.</p>'+actions(btn('close','Trở lại')))}
});
document.addEventListener('click',ev=>{let b=ev.target.closest('button[data-a]');if(b&&!b.disabled)act(b.dataset.a)});
panel.addEventListener('cancel',ev=>{ev.preventDefault();if(panel.querySelector('.close'))act('close')});
document.addEventListener('keydown',ev=>{
 if(ev.repeat||mode!=='play'||panel.open||e.mode!=='play'||ev.altKey||ev.ctrlKey||ev.metaKey)return;
 if(ev.code==='KeyI'){act('bag');return}
 if(ev.code==='KeyV'){bonesOn=!bonesOn;persistOptions();toast(bonesOn?'Đã hiện xương':'Đã ẩn xương');return}
 if(ev.code==='Escape'||ev.code==='KeyP'){ev.preventDefault();pause();return}
 const a={KeyQ:'wave',ShiftLeft:'roll',ShiftRight:'roll',KeyF:'flask',KeyJ:'attack',Space:'attack'}[ev.code];
 if(a){ev.preventDefault();keys[a]=true}if(ev.code.startsWith('Arrow'))ev.preventDefault();holds.add(ev.code)
});
document.addEventListener('keyup',ev=>holds.delete(ev.code));
function drag(ev){
 if(!pointer||ev.pointerId!==pointer.id)return;
 let x=ev.clientX-pointer.x,y=ev.clientY-pointer.y,l=Math.hypot(x,y)||1;
 pointer.dx=x/Math.max(l,18);pointer.dy=y/Math.max(l,18);
 $('#stick i').style.transform='translate('+x/Math.max(l,33)*33+'px,'+y/Math.max(l,33)*33+'px)'
}
cvs.onpointerdown=ev=>{
 if(panel.open||pointer)return;
 cvs.setPointerCapture(ev.pointerId);pointer={x:ev.clientX,y:ev.clientY,id:ev.pointerId,dx:0,dy:0};let box=cvs.getBoundingClientRect();
 let j=$('#stick');j.style.left=ev.clientX-box.left+'px';j.style.top=ev.clientY-box.top+'px';j.hidden=false;drag(ev)
};
cvs.onpointermove=drag;
cvs.onlostpointercapture=cvs.onpointercancel=cvs.onpointerup=ev=>{if(pointer&&pointer.id===ev.pointerId){pointer=null;$('#stick').hidden=true}};
let pressing=false,long=false,pressTimer;
$('#base').addEventListener('pointerdown',ev=>{
 let b=ev.target.closest('[data-a=attack]');if(!b)return;
 b.setPointerCapture(ev.pointerId);keys.attack=true;pressing=true;long=false;pressTimer=setTimeout(()=>{long=true},320)
});
function release(){pressing=false;clearTimeout(pressTimer)}
$('#base').onpointerup=$('#base').onpointercancel=release;
$('#base').addEventListener('click',ev=>{if(long&&ev.target.closest('[data-a=attack]')){ev.stopPropagation();long=false}},true);
function leave(){
 release();unkey();if(mode==='play'&&e&&e.mode==='play'){save();if(!panel.open)pause()}
}
window.addEventListener('blur',leave);document.addEventListener('visibilitychange',()=>{if(document.hidden)leave()});
window.addEventListener('pagehide',()=>{if(e)save()});
function death17(){
 show('dead','Ngọn đèn đã tắt','<p>Ấn đã phá và đồng hồ hồi sinh vẫn được giữ. Bạn và đối thủ còn sống sẽ hồi đầy máu khi trở lại.</p>'+actions(btn('title','Về tiêu đề'),btn('retry','Thử lại','gold')),false,false,'Ải '+state.at+' · Đã gục ngã')
}
function loop(t){
 if(modal==='studio')animateStudio(t);
 if(modal==='best')previewTick(t);
 let dt=Math.min(t-prev,50);prev=t;
 if(mode==='play'&&!panel.open&&e.mode==='play'){
  let down=(k,v)=>holds.has(k)||holds.has(v)?1:0;
  let x=pointer?pointer.dx:down('KeyD','ArrowRight')-down('KeyA','ArrowLeft');
  let y=pointer?pointer.dy:down('KeyS','ArrowDown')-down('KeyW','ArrowUp');
  tick(e,dt,{...keys,x,y,auto,attack:keys.attack||pressing||holds.has('Space')||holds.has('KeyJ')},Date.now());
  keys={};
  if(e.signal){tone(({cut:198,wave:682,heal:853,boss:110,hurt:78})[e.signal]||360,.12);e.signal=''}
  if(e.last){toast(e.last);e.last=''}else if(t>noticeUntil&&$('#flash').textContent)$('#flash').textContent='';
  if(e.dirty)save();drawArena(e);
  if(t>=nextHud||e.mode!=='play'){updateHud();nextHud=t+110}
  if(e.mode==='reward')reward();
  if(e.mode==='dead')death17()
 }
 requestAnimationFrame(loop)
}
initialize().then(()=>{
 bonesOn=options17.bones;document.documentElement.classList.toggle('quiet',!options17.effects);
 try{let raw=local(fieldKey);if(!raw)throw Error();setWorld(JSON.parse(raw),'Dữ liệu đã nạp · Đội 7')}catch{setWorld(DEFAULT,'Bản thử đám mây')}
 splash();requestAnimationFrame(loop)
}).catch(err=>{home.textContent=tr('Không thể tải trò chơi. Hãy kiểm tra bản tải xuống.');console.error(err)})










