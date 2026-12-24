"""The three towns between the chapters, read by map_pho.py: ALL gives back the maps, drawn as in map_an_ve.py. x to the right, z towards the viewer.
Shops stand along the back and at both sides, never between the viewer and the square; what is low stands in front. People are ("nguoi:CODE", x, z, turn, what they do): the codes are those of maps/pho/tran.json.
LAND: whose ground, light and growth a town has. A town keeps one way of building: the endings _go, _gach, _da of scripts/pho.gd."""
LAND = {"tran-1": 2, "tran-2": 6, "tran-3": 9}


def ALL(Map, curve, blob, hall, ring):
    M = []; add = lambda *a, **k: M.append(Map(*a, **k)); lie = lambda what, x, z: [what, x, z, 0]; who = lambda code, x, z, turn, does="": ["nguoi:" + code, x, z, turn, does]

    # ---------------------------------------------------------------- Ngã Ba Sồi: three roads meet under an oak; those who fled the fire sell what they saved
    add("tran-1", "Thị Trấn Ngã Ba Sồi", 2001, hall(-19.4, -12.4, 19.4, 13.0, 4.2) + [[[-1.0, -12.0, 2.2], [-1.4, -14.6, 1.8]]], rim="rung", start=[-18.4, 2.6], exit=[18.4, 2.2], door="khe", hour=16.8, sky=["quang", "gio", "nang_mua"], wild=.12, stones=["mushrooms", "stump"], bank=["oak", "autumn_tree", "oak", "apple_tree"], camp=[0, 2.4, 7.0],
        tone={"paved": .9, "flower": 1.0, "fern": .5},
        ways=[[[-18.4, 2.6, 1.3], [-11, 2.0, 1.4], [-5.0, 4.4, 1.6], [0, 5.0, 1.8], [5.4, 4.2, 1.6], [11, 2.0, 1.4], [18.4, 2.2, 1.3]], [[-5.6, 4.0, 1.2], [-5.2, -1.4, 1.4], [-1.2, -4.8, 1.6], [4.0, -2.2, 1.4], [5.6, 3.6, 1.2]], [[-1.2, -4.8, 1.2], [-1.0, -9, 1.0], [-1.3, -13.6, .9]], [[-15.4, -4.6, .9], [-9, -4.9, 1.2], [-1.2, -4.8, 1.4], [8, -4.9, 1.2], [15.0, -4.6, .9]], [[-12.2, 2.0, 1.0], [-12.0, -4.4, 1.0]], [[11.6, 2.0, 1.0], [11.8, -4.6, 1.0]]],
        things=[("cay_soi_gia", 0, 0, 0), ("quan_tro_go", -14.9, -8.6, 0), ("tiem_vu_khi_go", -9.0, -8.4, 0), ("tiem_giap_go", -4.3, -8.4, 0), ("tiem_duoc_go", 3.6, -8.4, 0), ("tiem_luong_go", 8.4, -8.4, 0), ("nha_pho_go", 13.2, -8.6, 0), ("nha_pho_go", 17.75, -10.4, 0),
                ("tiem_tap_hoa_go", 16.6, -2.2, -90), ("nha_pho_go", -17.0, -2.2, 90),
                ("forge", -16.6, 8.2, 90), ("anvil", -13.6, 7.4, 60), ("trough", -14.6, 10.8, 90), ("crates", -17.2, 11.4, 20), ("firewood", -17.6, 5.4, 90),
                ("sap_cho_go", -8.6, 8.6, 12), ("sap_cho_go", -4.4, 9.6, 6), ("sap_cho_go", 3.4, 9.6, -6), ("gieng_pho_go", -8.0, .2, 0), ("bang_tin_go", 7.4, -.8, -12), ("cauldron", 8.0, 8.6, 0), ("wood_bench", 6.6, 9.8, 20),
                ("cot_den_pho_go", -10.0, 4.2, 0), ("cot_den_pho_go", 9.4, 4.4, 180), ("cot_den_pho_go", 1.0, -6.0, 180), ("cot_den_pho_go", -7.4, -3.0, 0), ("cot_den_pho_go", 14.2, .6, 180), ("cot_den_pho_go", -14.4, .6, 0),
                # those who fled: carts, tents, a fire
                ("tent", 14.8, 9.2, -70), ("round_tent", 11.4, 11.0, 200, .8), ("cart", 16.8, 5.6, 80), ("handcart", 9.8, 6.0, 15), ("campfire", 12.2, 7.4), ("clothesline", 17.6, 12.0, 5, .8), ("barrels", -6.6, 11.4, 160),
                ("barrels", -11.6, -6.0, 0, .9), ("bench", -2.8, 7.4, 180), ("bench", 1.6, 7.6, 180), ("sea_garden", -.6, 11.8, 0), ("hens", -2.8, 11.6, 0), ("hen_coop", -11.4, 11.6, 150), ("haystack", -9.2, 12.0, None, .7), ("wattle", 4.2, 12.2, 0), ("wattle", 6.8, 12.2, 0), ("wattle", -13.8, 12.4, 0),
                ("sign", 2.4, -10.6, 0), ("sign", 15.6, 4.6, -30), ("crates", 5.9, -6.0, 10, .8)],
        folk=[who("vu_khi", -8.6, -5.7, 10, "work"), who("giap", -3.4, -5.7, -10, "work"), who("duoc", 4.6, -5.7, 0, "work"), who("luong", 9.2, -5.7, 0), who("tap_hoa", 13.8, -2.0, -90), who("ren", -12.7, 8.6, 200, "work"), who("thuoc", 8.4, 7.5, 200, "work"), who("khach_1", 1.4, 3.3, 20), who("khach_2", 13.2, 6.2, 210), who("khach_3", -13.8, -5.5, 20)],
        loot=[lie("vp-thao_duoc", -1.6, -11.6), lie("vp-cuon_giay", 16.4, 7.4)],
        idea="Ba con đường gặp nhau dưới một gốc sồi già hơn cả đường. Chiều xuống, người ta thắp đèn lên cành cho ai còn đang đi dễ thấy lối.", hint="Hỏi đường đi đâu, dân ở đây cũng chỉ về phía gốc sồi.")

    # ---------------------------------------------------------------- Bến Đèn: brick and boards on a black river, a hundred lamps
    add("tran-2", "Thị Trấn Bến Đèn", 2002, hall(-19.6, -12.6, 19.6, 13.0, 4.2), rim="rung", start=[-18.6, 1.0], exit=[18.6, 1.0], door="re", hour=21.0, sky=["quang", "suong", "mua_phun"], wild=.10, stones=["stump"], bank=["willow", "dead_tree", "willow"], camp=[-6, 1.2, 5.5],
        tone={"paved": 1.0, "green": .8, "reed": .7},
        streams=[[[2.4, -15.5, 2.3], [3.4, -8.0, 2.5], [2.8, 0, 2.5], [3.6, 7.5, 2.6], [2.6, 15.5, 2.5]]], bridges=[[-.9, 1.0, 6.7, 1.0, 1.15]],
        ways=[[[-18.6, 1.0, 1.2], [-12, 1.4, 1.4], [-6, 1.6, 2.4], [-1.4, 1.0, 1.4]], [[7.2, 1.0, 1.4], [12, 1.4, 1.6], [18.6, 1.0, 1.2]], [[-15.6, -4.8, 1.0], [-8, -5.0, 1.2], [-2.0, -4.6, 1.1], [-1.9, 1.0, 1.0], [-1.6, 8.4, .9]], [[7.9, -5.0, 1.0], [11, -5.0, 1.2], [13.4, -5.0, .9]], [[-10.2, 1.4, 1.1], [-10.2, -4.8, 1.0]], [[11.8, 1.4, 1.1], [11.8, -4.8, 1.0]], [[-6.4, 2.6, 1.1], [-7.0, 8.0, 1.0]], [[12.0, 1.8, 1.0], [12.2, 7.4, .9]]],
        things=[("quan_tro_gach", -15.2, -8.8, 0), ("tiem_luong_gach", -9.4, -8.6, 0), ("tiem_duoc_gach", -4.6, -8.6, 0), ("tiem_vu_khi_gach", 9.2, -8.6, 0), ("tiem_giap_gach", 14.0, -8.6, 0), ("nha_pho_gach", -17.0, -2.6, 90), ("tiem_tap_hoa_gach", 16.8, -2.8, -90), ("nha_pho_gach", -17.0, 10.4, 90), ("nha_pho_gach", 17.2, 10.6, -90),
                ("boat", 2.8, -4.4, 80), ("boat", 3.6, 6.2, 95), ("rowboat", 2.4, 10.2, 70), ("smack_afloat", 3.4, -9.4, 88, .8),
                ("mooring", 1.4, -2.6, 0), ("mooring", 5.0, 3.6, 0), ("mooring", 1.6, 8.8, 0), ("crane", 8.0, 5.0, 180, .8), ("crates", 9.4, 7.0, 20), ("barrels", 7.6, 8.6, 0), ("net_rack", 9.6, 11.2, 5), ("rope_works", 7.9, -3.0, 0),
                ("forge", -13.2, 9.4, 90), ("anvil", -10.8, 9.4, 40), ("trough", -13.0, 12.2, 0), ("firewood", -14.0, 6.4, 0), ("sea_garden", -17.2, 5.8, 0), ("hens", -15.4, 5.0, 0), ("handcart", 17.4, 6.2, 70), ("crates", 15.6, 6.9, -15, .8),
                ("sap_cho_gach", -4.4, 8.6, 0), ("sap_cho_gach", 12.6, 9.6, -5), ("sap_cho_gach", -7.6, 11.0, 8), ("gieng_pho_gach", -6.2, -1.4, 0), ("bang_tin_gach", -12.2, -1.6, 10), ("cauldron", 13.4, 4.4, 0), ("wood_bench", 11.6, 4.6, 110),
                ("bench", -4.0, 3.9, 180), ("bench", -8.4, 4.0, 180), ("bench", 9.6, -.6, 0), ("candles", -2.0, 4.4), ("candles", -2.2, 5.4), ("ghost_lantern", -.6, 11.4), ("willow", -4.0, 12.0, None, .9), ("willow", 6.8, 12.0, None, .8), ("sign", -15.6, 2.9, 20), ("barrels", 11.8, -5.9, 0, .8)]
               + [("cot_den_pho_gach", x, z, t) for x, z, t in [(-13.6, 2.9, 0), (-9.6, 3.0, 0), (-3.4, 2.9, 0), (-1.2, -2.0, 0), (-1.2, -6.0, 90), (-7.0, -3.4, 0), (-13.2, -3.4, 0), (8.0, 2.8, 0), (6.5, -1.0, 90), (12.0, -3.4, 0), (15.8, 2.7, 0), (-1.0, 6.4, 90), (6.8, 6.8, 90), (-10.4, 7.2, 0)]],
        folk=[who("luong", -8.6, -5.9, 0), who("duoc", -3.8, -5.9, 0, "work"), who("vu_khi", 9.8, -5.9, 0, "work"), who("giap", 14.8, -5.9, -10, "work"), who("tap_hoa", 13.9, -2.4, -90), who("ren", -9.8, 10.4, 200, "work"), who("thuoc", 14.6, 5.3, 230, "work"), who("khach_1", -2.6, 6.6, 90, "work"), who("khach_2", 8.6, -.9 + 1.0, 250), who("khach_3", -14.0, -5.7, 20)],
        loot=[lie("vp-thuoc_xanh", -.8, 12.2), lie("vp-da_kinh", 16.2, 11.6)],
        idea="Đêm nào bến cũng thắp đủ một trăm ngọn đèn, một ngọn cho mỗi chuyến đò chưa về. Nước sông đen và chậm, giữ từng đốm lửa nguyên một chỗ.", hint="Người chèo đò bảo cứ đi về phía có nhiều đèn nhất.")

    # ---------------------------------------------------------------- Chân Núi Khói: grey stone between snow and ash, hot springs
    add("tran-3", "Thị Trấn Chân Núi Khói", 2003, hall(-19.4, -12.4, 19.4, 13.0, 4.2), rim="da", start=[-18.4, 3.0], exit=[18.4, 1.6], door="khe", hour=9.5, sky=["may", "tro", "quang"], wild=.25, stones=["rocks"], bank=["pine", "basalt", "pine", "dead_tree"], camp=[0, 1.0, 5.5],
        tone={"paved": 1.0, "lava": 0.0, "cinder": 0.0, "snow": .42, "green": .25, "water": ["a8e0dc", "1f6a74", "4fa8ac", "f4fcfc"], "grass": ["4c524c", "8f9688", "7e8c8c", "a8a490"], "trod": ["6e6c6a", "a5a29c"], "earth": ["45434a", "6e6a6c"], "sun": "ffe6cc", "fog": "b4acac", "bg": "a39c9e"},
        ponds=[[-13.0, 8.4, 2.5, 1.6, "shallow"], [-7.4, 10.2, 1.8, 1.2, "shallow"]],
        ways=[[[-18.4, 3.0, 1.3], [-11, 3.4, 1.3], [-5, 2.4, 1.7], [0, 2.8, 2.0], [6, 2.4, 1.7], [12, 1.8, 1.4], [18.4, 1.6, 1.3]], [[-15.4, -4.8, .9], [-8, -5.0, 1.2], [0, -4.8, 1.6], [8, -5.0, 1.2], [15.2, -4.8, .9]], [[-4.6, 2.0, 1.2], [-4.2, -4.6, 1.2]], [[4.6, 2.0, 1.2], [4.4, -4.6, 1.2]], [[-10.4, 3.4, 1.0], [-10.2, 7.0, .8]], [[8.0, 2.4, 1.1], [8.6, 8.0, 1.0]], [[-.6, 3.2, 1.2], [-1.0, 8.6, 1.0]]],
        things=[("quan_tro_da", -14.8, -8.6, 0), ("tiem_duoc_da", -8.8, -8.5, 0), ("tiem_giap_da", -4.0, -8.5, 0), ("nha_pho_da", .8, -8.6, 0), ("tiem_vu_khi_da", 5.4, -8.5, 0), ("tiem_luong_da", 10.2, -8.5, 0), ("nha_pho_da", 14.9, -8.6, 0), ("nha_pho_da", -17.0, -2.2, 90), ("tiem_tap_hoa_da", 16.6, -3.0, -90),
                ("gieng_pho_da", 0, -.9, 0), ("lo_gom", 12.6, 9.6, -20), ("crates", 15.6, 11.0, 10), ("sap_cho_da", 5.2, 8.4, -4), ("sap_cho_da", 1.6, 10.0, 3), ("handcart", 5.6, 11.4, 10), ("bench", 1.4, 7.0, 180), ("stool", 10.2, 9.0, 40),
                ("forge", 16.6, 6.4, -90), ("anvil", 14.0, 6.2, -40), ("trough", 17.2, 9.4, 90), ("firewood", 9.6, 12.0, 0), ("bang_tin_da", -7.0, -1.8, 10), ("cauldron", -2.8, 9.2, 0), ("wash_tub", -10.0, 8.9, 0), ("clothesline", -14.6, 11.6, 0), ("wood_bench", -9.6, 5.2, 180), ("settle", -16.6, 7.0, 90), ("bench", -4.9, 11.6, 180),
                ("rocks", -15.6, 9.6, None, .7), ("rocks", -10.4, 11.0, None, .6), ("rocks", -5.2, 9.2, None, .6), ("pine", 7.6, -1.4, None, .7), ("pine", -11.6, -1.6, None, .7), ("cairn", 11.6, -1.2), ("barrels", -13.4, -5.6, 0, .8), ("round_table", -1.2, 11.6, 0), ("sign", 13.4, 3.9, -25), ("sign", -15.2, 5.0, 25),
                ("cot_den_pho_da", -13.4, 1.4, 0), ("cot_den_pho_da", -7.4, 4.6, 0), ("cot_den_pho_da", -2.4, -3.0, 0), ("cot_den_pho_da", 2.5, -3.0, 0), ("cot_den_pho_da", 3.0, 5.2, 0), ("cot_den_pho_da", 10.4, 4.0, 0), ("cot_den_pho_da", 12.4, -3.2, 0), ("cot_den_pho_da", -12.6, -3.2, 0), ("cot_den_pho_da", -18.2, 1.0, 0), ("cot_den_pho_da", 18.4, 0.1, 0)],
        folk=[who("duoc", -8.0, -5.8, 0, "work"), who("giap", -3.2, -5.8, 0, "work"), who("vu_khi", 6.2, -5.8, 0, "work"), who("luong", 11.0, -5.8, 0), who("tap_hoa", 13.8, -2.6, -90), who("ren", 13.6, 7.6, 150, "work"), who("thuoc", -3.0, 7.9, 30, "work"), who("khach_1", 10.2, 7.2, 60, "work"), who("khach_2", -8.4, 7.4, 230), who("khach_3", -13.6, -5.5, 20)],
        loot=[lie("vp-thuoc_mau", -17.0, 11.6), lie("vp-quang_sao", 17.4, 11.8)],
        idea="Một bên mái là tuyết, một bên là tro, giữa thị trấn nước nóng chảy quanh năm. Người ở đây nói núi chỉ đang ngủ, và họ nói rất khẽ.", hint="Thấy tuyết ngả màu xám và ngửi thấy mùi lưu huỳnh là sắp tới nơi có giường ấm.")
    return M
