"""The hundred briefs: 10 lands with 10 stages each. Stage 1 is the camp of the chapter, 2 to 9 are hunting grounds that grow wilder and darker, 10 is the ground of the boss.
A line: frame | light | Vietnamese name | what the place is | things it must have | things that belong together | near the start | near the exit"""
LANDS = {
 1: ("Làng Tro", "a village that burned down last night, ash on the ground, glowing cracks", "apple_tree dead_tree ash_tree rocks stump", "house burnt_house well windmill haystack scarecrow fence cart grave chest crates barrels lantern sign campfire tent stall bench banner skull_pile fallen_log"),
 2: ("Rừng Hươu Trắng", "an old golden oak forest with amber water", "oak hollow_oak autumn_tree rocks stump fallen_log mushrooms", "tent round_tent campfire bench standing_stone sign crates barrels lantern chest cart well skull_pile altar stall banner forge anvil trough"),
 3: ("Đầm Sương", "a misty swamp with rotten bridges and cold ghost lights", "willow dead_tree autumn_tree rocks stump fallen_log", "tent round_tent stall forge anvil trough campfire bench crates barrels lantern ghost_lantern stilt_hut boat gate_tall gate_broken sign skull_pile net_rack grave wreck chest standing_stone mushrooms altar"),
 4: ("Mỏ Đồng Đỏ", "a copper mine between red cliffs", "dead_tree pine rocks stump", "mine_gate mine_cart rail ore crystal crane forge anvil trough crates barrels lantern tent campfire bench sign chest skull_pile cart weapon_rack stall fallen_log"),
 5: ("Tu Viện Câm", "a silent abbey with graveyards and broken walls", "yew dead_tree rocks", "chapel bell_tower abbey_wall grave crypt statue candles altar column well fence bench lantern ghost_lantern chest cart gate_tall gate_broken tent campfire stall skull_pile crates"),
 6: ("Bến Đò Đen", "a black ferry harbour at night in the rain", "willow dead_tree rocks stump", "dock ship wreck boat stilt_hut net_rack lighthouse lantern ghost_lantern barrels crates house stall sign campfire tent bench chest skull_pile cart fallen_log banner"),
 7: ("Thành Đổ", "a ruined castle after a lost war", "autumn_tree dead_tree oak rocks stump", "castle_wall tower banner weapon_rack dummy statue cart crates barrels forge anvil trough tent campfire bench lantern gate_tall gate_broken well sword_grave grave chest stall column skull_pile"),
 8: ("Đồng Băng Camlann", "a frozen battlefield under snow", "pine dead_tree rocks", "banner horse_bones ice_spikes sword_grave cairn tent round_tent campfire crates barrels weapon_rack grave standing_stone skull_pile chest lantern cart stall bench sign fence statue"),
 9: ("Núi Lửa Ngủ", "a waking volcano with streams of lava", "ash_tree basalt rocks", "dragon_bones obsidian vent altar column skull_pile forge anvil trough tent campfire crates chest banner standing_stone lantern gate_tall gate_broken sword_grave weapon_rack stall statue mine_cart barrels"),
 10: ("Đảo Avalon", "the silver island of the dead kings", "silver_tree willow oak rocks", "white_tower arch swan column statue standing_stone altar throne candles well lantern bench tent stall banner chest boat dock grave ghost_lantern campfire fence crates")}
STAGES = """
1
quang_truong|chieu|Sân Giếng Làng Tro|The village square that is left: people who were spared camp round the old well with a stall and a cart. Burned houses stand further off.|well 1, tent 2, campfire 1, bench 2, stall 1, cart 1, burnt_house 2, house 1, crates 1, barrels 1, lantern 3, apple_tree 4|tent campfire bench||
suoi_doc|chieu|Vườn Táo Cháy|An apple orchard at the edge of the village, half of it burned. A farmhouse with a haystack and a fence stands in the clean half.|apple_tree 8, ash_tree 4, house 1, haystack 2, fence 4, cart 1, scarecrow 1, rocks 3|house haystack||
nga_ba|chieu|Ngã Ba Cối Xay|A broken windmill stands over a crossroads, with fields of haystacks and scarecrows about it.|windmill 1, haystack 5, scarecrow 2, fence 5, sign 1, cart 1, dead_tree 4, apple_tree 3|windmill cart|sign|
khong_nuoc|chieu|Xóm Nhà Cháy|A row of burned houses along a winding lane; crates and barrels were left lying in flight.|burnt_house 4, crates 3, barrels 3, cart 2, fence 3, ash_tree 5, well 1, rocks 3|||
suoi_cheo|bao|Cầu Ván Khói|Smoke lies over a stream. A small guard post with a banner watches the bridge; ash trees everywhere.|tent 1, campfire 1, banner 2, crates 2, ash_tree 7, dead_tree 3, burnt_house 1, fallen_log 2, rocks 4|tent campfire banner||
bac_thang|dem|Nghĩa Địa Ngoài Làng|The graveyard outside the village on rising ground, with fresh graves in rows and one lantern lit.|grave 9, lantern 2, fence 4, dead_tree 6, ash_tree 3, skull_pile 1, cart 1, rocks 4|grave||
hai_suoi|dem|Đồng Rơm Đêm|Harvest fields between two brooks at night. Haystacks stand in rows, scarecrows watch.|haystack 7, scarecrow 3, fence 5, lantern 3, cart 1, apple_tree 4, dead_tree 3|||
suoi_ngang|dem|Trại Kẻ Cướp|Robbers camp south of the brook with stolen goods; the way to them leads over a small bridge.|tent 3, campfire 1, chest 1, crates 3, barrels 2, banner 1, skull_pile 1, dead_tree 5, ash_tree 4, rocks 3|tent campfire chest||
hem_nui|bao|Lối Tro Than|A gully of burned rock where nothing grows any more, with the last burned house and many bones.|ash_tree 9, burnt_house 1, skull_pile 3, rocks 7, grave 3, fallen_log 2, cart 1|||
san_trum|bao|Tòa Thị Chính Cháy|The ground where the burned knight Corvan waits. Burned houses, banners and graves ring an open square.|burnt_house 3, banner 4, skull_pile 2, grave 4, ash_tree 5, rocks 3|||
2
suoi_doc|sang|Trại Thợ Săn|The hunters' camp under old oaks: tents round a fire, a stall with skins and a small forge.|tent 2, round_tent 1, campfire 1, bench 2, stall 1, forge 1, anvil 1, crates 1, lantern 2, oak 5, mushrooms 2|tent campfire bench||
khong_nuoc|sang|Lối Mòn Lá Vàng|A winding path under golden leaves with hollow oaks and mushrooms on both sides.|oak 7, hollow_oak 2, autumn_tree 5, mushrooms 5, fallen_log 2, stump 2, rocks 3, sign 1|||
suoi_cheo|sang|Suối Hổ Phách|The amber stream runs across the wood. A hunter left a tent and a cart beside it.|oak 6, autumn_tree 5, tent 1, cart 1, mushrooms 4, rocks 5, fallen_log 2, stump 2|tent cart||
dao_giua|sang|Hồ Mắt Hươu|The path parts round a still pond. Standing stones and oaks look into the water.|standing_stone 5, oak 7, autumn_tree 4, mushrooms 4, rocks 4, bench 1, lantern 2|||
nga_ba|chieu|Vòng Đá Cổ|A ring of standing stones with an altar in the wood, near a crossing of paths.|standing_stone 7, altar 1, oak 6, hollow_oak 1, mushrooms 3, autumn_tree 4, rocks 3|standing_stone altar||
hai_suoi|chieu|Đảo Sồi Rỗng|Between two brooks stand the oldest hollow oaks of the wood.|hollow_oak 4, oak 5, mushrooms 6, fallen_log 2, stump 3, rocks 4, autumn_tree 3|hollow_oak||
vach_da|chieu|Sườn Đồi Nấm|A slope under a rock wall, full of giant mushrooms, with an old well.|mushrooms 9, oak 5, autumn_tree 4, well 1, rocks 5, fallen_log 2, stump 2|||
suoi_ngang|dem|Trại Bẫy Bỏ Hoang|A forsaken trappers' camp south of the brook at night: cold tents, bones and barrels.|tent 2, skull_pile 2, barrels 2, crates 2, lantern 2, oak 6, dead_tree 0, autumn_tree 4, fallen_log 2, rocks 3|tent barrels skull_pile||
bac_thang|dem|Rừng Đom Đóm|The darkest part of the wood where fireflies dance over stones and hollow trees.|oak 8, hollow_oak 2, standing_stone 3, mushrooms 6, rocks 5, stump 2, fallen_log 2|||
san_dao|chieu|Thánh Địa Hươu Trắng|The holy glade of the Golden Stag, ringed by water. Oaks and standing stones stand round the open ground.|standing_stone 6, oak 6, hollow_oak 1, mushrooms 4, altar 1, autumn_tree 3|||
3
suoi_doc|sang|Trại Đầm Lầy|The swamp camp.|tent 2|||
ho_bac|sang|Chợ Cá Bên Đầm|A fish market on the lake shore with stalls, barrels and nets; boats and a stilt hut stand in the lake.|stall 3, barrels 3, crates 2, net_rack 2, boat 2, stilt_hut 1, campfire 1, lantern 4, willow 4, autumn_tree 3|stall barrels crates||
suoi_cheo|sang|Lò Rèn Hoang|A forsaken forge among dead trees and cold ghost lanterns beside a stream. The exit leads through an old broken gate.|forge 1, anvil 1, trough 1, ghost_lantern 4, dead_tree 6, willow 3, gate_tall 1, gate_broken 1, rocks 4, stump 2|forge anvil trough||gate_tall gate_broken
hai_suoi|chieu|Lối Liễu Rũ|A wet path under hanging willows between two streams, with stumps and logs.|willow 8, stump 3, fallen_log 3, rocks 4, lantern 3, sign 1, mushrooms 3|||
ho_nam|chieu|Bến Thuyền Mục|A rotten landing on the southern lake: wrecks in the water, nets and barrels on the shore.|wreck 2, boat 1, net_rack 2, barrels 2, crates 2, round_tent 1, campfire 1, willow 5, dead_tree 3, rocks 3|round_tent campfire||
dao_giua|chieu|Vũng Nước Lặng|The road parts round a black pool. Ghost lanterns stand at its shore.|ghost_lantern 5, willow 5, dead_tree 5, rocks 4, fallen_log 2, stump 2, skull_pile 1|||
khong_nuoc|dem|Mộ Chìm|Sunken graves on both sides of a winding path, lit only by ghost lanterns.|grave 8, ghost_lantern 4, dead_tree 7, willow 2, rocks 4, skull_pile 2|grave||
suoi_ngang|dem|Trại Người Lạc|Those who lost their way camped south of the water and never left: torn tents, bones, a chest.|tent 2, skull_pile 2, chest 1, crates 1, ghost_lantern 3, dead_tree 7, willow 3, rocks 4, stump 2|tent chest||
nga_ba|bao|Bàn Thờ Rêu|A mossy altar with standing stones at a crossing deep in the swamp.|altar 1, standing_stone 5, dead_tree 8, ghost_lantern 3, rocks 5, mushrooms 3, fallen_log 2|altar standing_stone||
san_dao|bao|Ổ Rắn Độc|The nest of the Venom Serpent: an open island in black water, bones and dead trees round it.|skull_pile 5, dead_tree 7, ghost_lantern 4, rocks 5, fallen_log 2|||
4
vach_da|sang|Trại Thợ Mỏ|The miners' camp under the red cliff with a forge, a stall and the first gate of the mine.|mine_gate 1, tent 2, campfire 1, bench 2, forge 1, anvil 1, stall 1, crates 2, barrels 1, lantern 3, ore 2|tent campfire bench||
hem_nui|sang|Đường Ray Cũ|Old rails run through a gorge; carts stand forgotten beside them.|rail 6, mine_cart 3, ore 3, rocks 6, lantern 4, dead_tree 3, crates 2, barrels 2|||
suoi_doc|sang|Bến Rửa Quặng|Ore is washed at the copper-green stream: cranes, heaps of ore and troughs.|crane 2, ore 5, trough 2, barrels 3, crates 2, mine_cart 2, rocks 5, pine 3, lantern 2|crane ore trough||
vach_da|chieu|Cửa Hầm Sập|A fallen mine gate; beams, stones and carts lie about before it.|mine_gate 1, mine_cart 2, rocks 8, fallen_log 3, crates 2, skull_pile 1, lantern 3, ore 3, rail 3|mine_gate mine_cart||
bac_thang|chieu|Lò Nấu Đồng|The copper smelter: forges in a row with heaps of ore, barrels and carts.|forge 2, anvil 2, trough 1, ore 5, mine_cart 2, barrels 3, crates 2, lantern 3, rocks 4|forge anvil trough||
hai_suoi|chieu|Hai Khe Nước Đồng|Two green brooks cut the red ground; cranes lift ore over them.|crane 2, ore 4, crystal 3, rocks 6, pine 4, dead_tree 3, mine_cart 1, barrels 1, lantern 2|||
hem_nui|dem|Hẻm Tinh Thể|A dark gorge where copper crystals glow out of the rock.|crystal 9, rocks 7, ore 3, lantern 2, skull_pile 1, mine_cart 1, dead_tree 2|||
khong_nuoc|dem|Bãi Thải Đá|The spoil heaps of the mine at night, with broken carts and a guard's fire.|rocks 9, ore 5, mine_cart 3, tent 1, campfire 1, weapon_rack 1, crates 2, crystal 2, stump 2|tent campfire weapon_rack||
vach_da|bao|Hầm Sâu Số Chín|The deepest gate, sealed long ago: bones, crystals and cold lamps before it.|mine_gate 1, crystal 6, skull_pile 3, rocks 6, rail 3, mine_cart 1, chest 1, ore 2, lantern 2|mine_gate skull_pile||
san_trum|bao|Lòng Núi Đồng|The hall of the Stone Giant, open to the sky, ringed by ore, crystals and broken cranes.|crystal 6, ore 4, crane 1, rocks 6, mine_cart 2, skull_pile 2|||
5
quang_truong|sang|Sân Tu Viện|The abbey yard where pilgrims rest: a chapel, a well, a stall and tents round a fire.|chapel 1, well 1, tent 2, campfire 1, bench 3, stall 1, lantern 3, statue 1, yew 5, crates 1|tent campfire bench||
suoi_doc|sang|Cổng Hành Hương|The pilgrims' gate: statues and yews line the way, a broken wall stands behind.|statue 3, yew 7, abbey_wall 3, gate_tall 1, gate_broken 1, candles 2, rocks 2, bench 1, lantern 2|||gate_tall gate_broken
nga_ba|sang|Vườn Thuốc Câm|The herb garden of the monks: fences, a well and benches between yews.|fence 7, well 1, bench 3, yew 6, statue 1, cart 1, lantern 2, crates 1|||
bac_thang|chieu|Nghĩa Địa Tu Sĩ|The monks' graveyard with graves in long rows, candles and a crypt.|grave 10, crypt 1, candles 3, yew 5, abbey_wall 1, statue 1, dead_tree 2|grave candles||
khong_nuoc|chieu|Hành Lang Gãy|Broken arcades: columns and walls stand on both sides of a paved way.|column 7, abbey_wall 5, statue 2, candles 2, yew 3, rocks 4, bench 1|||
hai_suoi|chieu|Tháp Chuông Không Lưỡi|The bell tower between two brooks. Its bell has not rung for a hundred years.|bell_tower 1, abbey_wall 3, grave 4, yew 5, candles 2, statue 2, rocks 3|bell_tower candles||
dao_giua|dem|Hồ Nến|Candles burn round a still pool by night; crypts stand behind.|candles 7, crypt 2, yew 6, statue 2, grave 3, column 3|||
suoi_ngang|dem|Khu Hầm Mộ|The crypts south of the water: the dead of many wars, watched by stone angels.|crypt 3, grave 7, statue 3, ghost_lantern 3, dead_tree 4, yew 3, skull_pile 2|crypt grave||
vach_da|bao|Vách Kinh Khắc|Under the wall of carved prayers stand a forgotten altar and a ruined chapel.|chapel 1, altar 1, abbey_wall 4, column 3, candles 4, dead_tree 4, rocks 4, skull_pile 2|altar candles||
san_trum|bao|Chính Điện Mất Mái|The roofless great hall where the Abbot waits: columns, broken walls and candles round open flagstones.|column 6, abbey_wall 4, candles 5, statue 2, grave 2, yew 3|||
6
ho_bac|chieu|Bến Đò Lữ Khách|The landing where travellers wait: an inn, a stall, barrels, and the black ferry at its dock.|house 1, dock 1, ship 1, stall 1, campfire 1, bench 2, tent 1, barrels 2, crates 2, lantern 4, sign 1, willow 3|tent campfire bench||
suoi_doc|dem|Xóm Chài|A fishing hamlet beside the river with drying nets and boats' goods.|house 3, net_rack 4, barrels 3, crates 2, lantern 4, willow 4, stump 2, cart 1|house net_rack||
ho_nam|dem|Bãi Lưới Rách|Torn nets hang along the southern shore. A dock runs out between wrecks.|net_rack 6, dock 1, wreck 2, barrels 3, crates 2, lantern 3, dead_tree 4, rocks 4|||
ho_bac|dem|Ngọn Hải Đăng Cũ|An old lighthouse stands on the shore and throws its light over wrecks.|lighthouse 1, wreck 2, crates 2, barrels 2, rocks 7, dead_tree 4, lantern 2, fallen_log 2, net_rack 1|||
hai_suoi|dem|Kho Hàng Ướt|Between two canals lie the storehouses with heaps of crates and barrels.|house 2, crates 6, barrels 5, lantern 4, cart 2, sign 1, willow 3, stump 2|crates barrels house||
khong_nuoc|dem|Đường Đèn Ma|A winding road where ghost lanterns lead travellers astray.|ghost_lantern 7, dead_tree 7, willow 4, rocks 4, skull_pile 1, sign 1, fallen_log 2|||
suoi_ngang|bao|Trại Buôn Lậu|Smugglers hide south of the water with their goods and a chest.|tent 3, campfire 1, chest 1, crates 4, barrels 3, lantern 2, willow 4, dead_tree 3, rocks 3|tent campfire chest||
ho_nam|bao|Nghĩa Địa Tàu|The graveyard of ships: wrecks in the water, masts and bones on land.|wreck 3, skull_pile 3, fallen_log 4, rocks 6, dead_tree 5, ghost_lantern 3, crates 2|||
dao_giua|bao|Vũng Xoáy Đen|The road parts round the black whirl; cold lights and dead willows stand at its rim.|ghost_lantern 5, willow 5, dead_tree 5, rocks 5, skull_pile 2, barrels 1|||
san_dao|bao|Bến Cuối Cùng|The last landing, where the Black Ferryman waits on an island with ghost lanterns round it.|ghost_lantern 6, dead_tree 5, rocks 5, skull_pile 3, barrels 1, crates 1|||
7
quang_truong|sang|Sân Trong Còn Đứng|The last standing courtyard: soldiers camp round the well with a forge and a stall under a tower.|tower 1, tent 2, campfire 1, bench 2, forge 1, anvil 1, stall 1, weapon_rack 1, banner 3, castle_wall 2, well 1|tent campfire bench||
suoi_doc|sang|Cầu Hào Nước|The moat bridge with a gate; walls stand on both sides of the water.|castle_wall 5, tower 1, banner 3, gate_tall 1, gate_broken 1, cart 1, crates 2, autumn_tree 4, rocks 3|||gate_tall gate_broken
nga_ba|sang|Bãi Tập Lính Mới|The training ground: dummies in rows, racks of weapons, benches.|dummy 7, weapon_rack 3, bench 2, banner 2, fence 0, castle_wall 2, barrels 2, autumn_tree 4, lantern 2|dummy weapon_rack||
bac_thang|chieu|Phố Dưới Thành|The street below the castle with broken walls, carts and a dry well.|castle_wall 4, cart 3, well 1, crates 3, barrels 3, lantern 2, autumn_tree 4, rocks 4|||
khong_nuoc|chieu|Kho Vũ Khí Đổ|The fallen armoury: racks, crates and swords lie between broken walls.|weapon_rack 5, crates 4, sword_grave 3, castle_wall 4, banner 1, chest 1, dead_tree 3, rocks 3|weapon_rack crates||
hai_suoi|chieu|Hai Tầng Hào|Two moats and between them the outer wall with its broken towers.|tower 2, castle_wall 5, banner 2, rocks 5, dead_tree 3, autumn_tree 3, sword_grave 2|||
vach_da|dem|Chân Thành Bắc|Under the northern rock lie those who fell from the wall; a small watch fire burns.|grave 6, sword_grave 4, tent 1, campfire 1, castle_wall 3, banner 1, dead_tree 4, rocks 3, lantern 1|tent campfire||
suoi_ngang|dem|Doanh Trại Bỏ Trống|The empty barracks south of the water: rows of tents, no fire, a statue of the old king.|tent 5, statue 1, weapon_rack 2, banner 3, crates 2, barrels 2, dead_tree 4, rocks 3|tent banner||
hem_nui|bao|Khe Tường Vỡ|The breach: rubble hills and the last broken walls where the enemy came in.|castle_wall 5, rocks 7, sword_grave 4, skull_pile 3, banner 2, cart 1, dead_tree 3|||
san_trum|bao|Sân Đấu Khiên Gãy|The tilting yard of the Knight of the Broken Shield, with banners, statues and walls round it.|banner 6, castle_wall 4, statue 2, weapon_rack 2, sword_grave 3, tower 1|||
8
suoi_doc|sang|Trại Lữ Đoàn Băng|The camp of the frozen company: round tents about a fire, a stall and supplies.|round_tent 2, tent 1, campfire 1, bench 2, stall 1, weapon_rack 1, crates 2, barrels 1, banner 2, pine 5|round_tent campfire bench||
khong_nuoc|sang|Rừng Thông Trắng|A white pine wood with a winding track and stone cairns that show the way.|pine 12, cairn 4, rocks 4, dead_tree 2, sign 1, fence 2, lantern 1|||
bac_thang|sang|Đồi Cờ Rách|A hill of torn banners where the first charge broke.|banner 7, sword_grave 5, horse_bones 2, rocks 4, pine 4, cairn 1|banner sword_grave||
hai_suoi|chieu|Hai Dòng Băng Trôi|Two rivers with drifting ice; between them the dead horses of the riders.|horse_bones 4, ice_spikes 4, pine 6, rocks 4, sword_grave 2, cairn 2|||
vach_da|chieu|Vách Băng Xanh|Blue ice grows out of the foot of the cliff; an old watch post was given up.|ice_spikes 8, tent 1, campfire 1, crates 1, pine 5, rocks 5, banner 1, weapon_rack 1|tent campfire weapon_rack||
dao_giua|chieu|Hồ Gương Đông Cứng|The frozen lake in the middle of the plain, ringed by standing stones and ice.|standing_stone 5, ice_spikes 5, pine 7, rocks 3, cairn 2, horse_bones 1|||
suoi_ngang|dem|Mồ Tập Thể|The mass grave south of the river: rows of graves, cairns and a stone king.|grave 9, cairn 3, statue 1, sword_grave 3, dead_tree 4, pine 3, skull_pile 1, lantern 1|grave cairn||
nga_ba|dem|Ngã Ba Gió Hú|A crossing in the snowstorm, with bones, broken carts and one lantern.|sign 1, lantern 2, cart 2, horse_bones 2, ice_spikes 3, pine 6, rocks 4, crates 2|cart crates|sign|
hem_nui|bao|Khe Răng Băng|A gorge full of ice like teeth, bones between them.|ice_spikes 10, skull_pile 3, rocks 6, sword_grave 2, dead_tree 3, horse_bones 1|||
san_trum|bao|Ngai Băng Camlann|The place where the Crystal Queen fell and rose: ice, banners and horse bones round an open field of snow.|ice_spikes 8, banner 4, horse_bones 2, sword_grave 3, cairn 1, pine 2|||
9
vach_da|sang|Trại Săn Rồng|The dragon hunters' camp on cold rock: tents, a forge, racks of weapons, a stall.|tent 3, campfire 1, forge 1, anvil 1, weapon_rack 2, stall 1, crates 2, barrels 1, banner 1, basalt 2|tent campfire||
suoi_doc|sang|Cầu Đá Đầu Tiên|The first stone bridge over the lava, with columns of basalt and vents.|basalt 5, vent 3, obsidian 3, ash_tree 4, rocks 5, statue 1, lantern 1|||
hem_nui|sang|Hẻm Hắc Diện Thạch|A gorge of black glass; obsidian blades grow from the ground.|obsidian 9, basalt 4, rocks 5, vent 2, skull_pile 2, ash_tree 2|||
khong_nuoc|chieu|Rừng Cây Tro|A burned wood where embers still glow in the trunks.|ash_tree 11, rocks 5, vent 2, obsidian 2, skull_pile 1, basalt 2, tent 1, chest 1|||
hai_suoi|chieu|Hai Dòng Dung Nham|Two rivers of lava; between them lie the bones of a young dragon.|dragon_bones 1, basalt 4, vent 3, obsidian 4, ash_tree 3, rocks 4, skull_pile 1|dragon_bones skull_pile||
nga_ba|chieu|Đền Thờ Lửa|A temple of the fire cult at a crossing: an altar between broken columns.|altar 1, column 6, statue 2, vent 2, basalt 3, rocks 4, skull_pile 2, banner 2|altar column||
dao_giua|dem|Miệng Phun Nhỏ|The road runs round a small crater full of lava, with vents all about.|vent 6, basalt 5, obsidian 4, rocks 5, ash_tree 3, sword_grave 1|||
suoi_ngang|dem|Nghĩa Địa Rồng|South of the lava lie the bones of the old dragons in a wide field.|dragon_bones 3, skull_pile 3, obsidian 3, basalt 4, rocks 3, ash_tree 3|||
bac_thang|bao|Lối Lên Miệng Núi|The last climb: vents, black glass and the swords of those who tried before.|vent 5, sword_grave 5, obsidian 4, basalt 4, skull_pile 2, ash_tree 2, banner 1|||
san_dao|bao|Tổ Rồng Lửa|The nest of the Fire Dragon, a black island in a ring of lava, bones and vents round it.|dragon_bones 1, vent 4, obsidian 5, basalt 4, skull_pile 3|||
10
ho_nam|sang|Bến Bờ Bạc|The silver shore where the hero lands: a dock, tents of the last faithful, a stall and swans of stone.|dock 1, boat 1, tent 2, campfire 1, bench 2, stall 1, swan 2, silver_tree 5, lantern 2, banner 1|tent campfire bench||
suoi_doc|sang|Vườn Táo Bạc|The orchard of silver apples beside a clear stream with benches.|silver_tree 11, bench 3, swan 1, fence 3, well 1, standing_stone 2, column 1|||
dao_giua|sang|Hồ Gương|The mirror lake; swans of stone and willows look into it.|swan 4, willow 4, silver_tree 6, column 4, bench 2, standing_stone 1|||
nga_ba|sang|Ngã Ba Tháp Trắng|White towers stand over a crossing of marble ways.|white_tower 2, column 4, statue 2, silver_tree 6, banner 2, bench 2, lantern 1|||
hai_suoi|chieu|Hai Suối Trăng|Two moonlit brooks with ruined arcades between them.|column 7, silver_tree 6, statue 2, willow 3, standing_stone 2, candles 1, rocks 2|||
bac_thang|chieu|Đồi Đá Dựng|The hill of standing stones where kings were chosen, with an altar.|standing_stone 8, altar 1, silver_tree 5, candles 2, rocks 3, oak 3, swan 1|standing_stone altar||
quang_truong|chieu|Quảng Trường Các Vua|The square of the dead kings: their statues ring a marble floor.|statue 7, column 5, candles 3, silver_tree 4, banner 2, white_tower 1|||
suoi_ngang|dem|Lăng Mộ Hoàng Gia|South of the water lie the graves of the kings with candles and ghost lanterns.|grave 7, candles 4, ghost_lantern 3, statue 2, silver_tree 5, column 2, arch 1|grave candles||
ho_bac|dem|Cổng Sương|The Mist Gate on the northern shore, with columns and cold lights about it.|arch 1, column 5, ghost_lantern 4, standing_stone 3, willow 4, silver_tree 3, swan 1, rocks 2|arch column||
san_dao|bao|Ngai Vua Cuối Cùng|The last throne, on an island in the mirror lake, where Varro waits. Columns, statues and silver trees ring the floor.|throne 1, column 6, statue 3, silver_tree 5, candles 4, banner 2|||
"""


def briefs():
    out, land, n = {}, 0, 0
    for l in STAGES.strip().splitlines():
        if l.isdigit(): land, n = int(l), 0; continue
        n += 1; frame, light, name, text, needs, near, a, b = l.split("|"); L = LANDS[land]; key = f"c{land:02}-m{n:02}"
        out[key] = dict(key=key, land=land, stage=n, frame=frame, light=light, name=name, text=text, needs={k: int(v) for k, v in (q.split() for q in needs.split(", ")) if int(v)}, together=near.split(), at_start=a.split(), at_exit=b.split(), nature=L[2].split(), kit=L[2].split() + L[3].split(), place=L[1], land_name=L[0], seed=1000 * land + n)
    return out
if __name__ == "__main__":
    b = briefs(); bad = [(k, x) for k, q in b.items() for x in list(q["needs"]) + q["together"] + q["at_exit"] if x not in q["kit"]]; print(len(b), "briefs, kinds that are not in the kit:", bad); print(sorted(sum(q["needs"].values()) for q in b.values()))
