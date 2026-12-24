# Lỗi chuyển động của mọi thân

Bài dò tự viết tệp này, đừng sửa bằng tay: `python3 tuyen/thu-chuyen-dong.py`. Chỉ dò lại thân mình vừa sửa: thêm tên, ví dụ `python3 tuyen/thu-chuyen-dong.py soi phu_01`.

Đã dò 85 thân, 1076 động tác, 168558 khung hình: **236 lỗi, 1 lỗi nặng**. Số đo đã quy về người cao 1,7 m.

Máy chỉ đo được con số. Lỗi "nhẹ" có thể là cố ý (cú vung mạnh, con vật lết chân), nên xem hình rồi hãy sửa.

| Người sửa | Thân có lỗi | Nặng | Nhẹ |
|---|---|---|---|
| Quản lý 1 | 3 | 0 | 5 |
| Quản lý 2 | 4 | 0 | 12 |
| Quản lý 3 | 1 | 0 | 1 |
| Quản lý 4 | 6 | 0 | 24 |
| Chủ Tọa và họa sĩ (trùm chính) | 17 | 1 | 97 |
| Chưa giao: Cai, đồng đội, dân làng | 14 | 0 | 96 |

## Quản lý 1

Không thấy lỗi: `cung_gai`, `linh_khien`, `phu_03`.


### `ky_si`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.60 | xác chìm dưới đất (5 phần trăm thân) | nhẹ |

### `phu_01`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| run | cả động tác | chân trượt trên đất, trung bình 0.9 m/s | nhẹ |

### `phu_02`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 1.10 | bàn chân chìm 6 cm | nhẹ |
| attack3 | 1.50 | bàn chân chìm 5 cm | nhẹ |
| run | 0.30 | bàn chân chìm 6 cm | nhẹ |

## Quản lý 2

Không thấy lỗi: `hon_lanh`, `linh_xuong`, `ta_hon_lanh`, `tu_si_suong`.


### `phu_04`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 0.25 | da hoặc vải bị kéo giãn 17 cm giữa `spine` và `spine` | nhẹ |
| attack2 | 0.37 | da hoặc vải bị kéo giãn 22 cm giữa `spine` và `spine` | nhẹ |
| attack2 | 1.17 | chìm đất 12 cm (`hips`) | nhẹ |
| howl | 0.72 | da hoặc vải bị kéo giãn 18 cm giữa `spine` và `spine` | nhẹ |
| rise | 0.22 | da hoặc vải bị kéo giãn 23 cm giữa `spine` và `spine` | nhẹ |
| run | cả động tác | chân trượt trên đất, trung bình 1.4 m/s | nhẹ |

### `phu_05`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack3 | 1.63 | khuỷu xòe 145° so với chỗ nó tự buông (tay phải) | nhẹ |

### `phu_06`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 0.35 | chìm đất 11 cm (`hips`) | nhẹ |

### `ta_linh_xuong`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 0.72 | chân đang đứng mà trượt tổng cộng 42 cm (`toeL`) | nhẹ |
| attack2 | 0.80 | chân đang đứng mà trượt tổng cộng 58 cm (`toeL`) | nhẹ |
| attack2 | 0.85 | giật: `ixR` nhảy 14° trong một khung hình | nhẹ |
| howl | 1.00 | chân đang đứng mà trượt tổng cộng 60 cm (`footL`) | nhẹ |

## Quản lý 3

Không thấy lỗi: `doi_do`, `dom_lua`, `phu_07`, `qua_sat`, `ta_doi_do`, `ta_dom_lua`, `ta_qua_sat`.


### `phu_08`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.75 | da hoặc vải bị kéo giãn 17 cm giữa `q_shinR` và `q_shinR` | nhẹ |

## Quản lý 4

Không thấy lỗi: `phu_09`, `ta_nhen_dem`.


### `coc_dam`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| run | cả động tác | chân trượt trên đất, trung bình 0.4 m/s | nhẹ |
| run | 0.10 | khuỷu xòe 95° so với chỗ nó tự buông (tay trái) | nhẹ |
| run | 0.62 | tay quay 27° trong một khung hình (tay trái) | nhẹ |

### `nhen_dem`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.70 | hết động tác chết mà `leg3bL` còn đang chạy 0.6 m/s rồi dừng khựng | nhẹ |

### `phu_10`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 1.40 | khuỷu xòe 114° so với chỗ nó tự buông (tay trái) | nhẹ |
| cut1 | 0.10 | khuỷu xòe 133° so với chỗ nó tự buông (tay trái) | nhẹ |
| die_cung | 1.83 | chân đang đứng mà trượt tổng cộng 65 cm (`footL`) | nhẹ |
| die_dao | 1.83 | chân đang đứng mà trượt tổng cộng 62 cm (`footL`) | nhẹ |
| die_kiem | 1.83 | chân đang đứng mà trượt tổng cộng 63 cm (`footL`) | nhẹ |
| die_nang | 1.83 | chân đang đứng mà trượt tổng cộng 62 cm (`footL`) | nhẹ |
| die_tay | 1.87 | chân đang đứng mà trượt tổng cộng 66 cm (`toeL`) | nhẹ |
| slam | 0.40 | cẳng tay hoặc bàn tay lún vào người 7 cm (tay trái) | nhẹ |
| slam | 0.95 | giật: `shinR` nhảy 8 cm trong một khung hình | nhẹ |
| smash | 0.50 | cẳng tay hoặc bàn tay lún vào người 5 cm (tay trái) | nhẹ |
| stab | 0.60 | giật: `shinR` nhảy 9 cm trong một khung hình | nhẹ |
| sweep | 0.40 | cẳng tay hoặc bàn tay lún vào người 7 cm (tay trái) | nhẹ |
| thrust | 0.00 | giật: `shinR` nhảy 7 cm trong một khung hình | nhẹ |
| thrust | 0.35 | giật: `itemR` nhảy 34° trong một khung hình | nhẹ |

### `soi`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 0.52 | chân đang đứng mà trượt tổng cộng 49 cm (`pawL`) | nhẹ |
| attack2 | 0.90 | chân đang đứng mà trượt tổng cộng 81 cm (`pawR`) | nhẹ |
| run | cả động tác | chân trượt trên đất, trung bình 0.6 m/s | nhẹ |

### `ta_coc_dam`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| run | 0.92 | khựng ở chỗ lặp: `chanL2` đổi tốc độ đột ngột 2.6 m/s | nhẹ |
| walk | 0.23 | khuỷu xòe 85° so với chỗ nó tự buông (tay phải) | nhẹ |

### `ta_soi`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| walk | 0.40 | bàn chân chìm 5 cm | nhẹ |

## Chủ Tọa và họa sĩ (trùm chính)

Không thấy lỗi: `trum_04_2`, `trum_08`, `trum_08_2`.


### `trum_01`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| great3 | 3.45 | chân đang đứng mà trượt tổng cộng 31 cm (`hpawL`) | nhẹ |

### `trum_01_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 1.17 | chìm đất 15 cm (`gacL`) | nhẹ |
| great3 | 2.20 | chìm đất 20 cm (`bia0`) | nhẹ |
| great4 | 4.20 | chìm đất 17 cm (`bia2`) | nhẹ |

### `trum_02`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 0.45 | giật: `f_index_03_L` nhảy 6 cm trong một khung hình | nhẹ |
| attack1 | 1.95 | chân đang đứng mà trượt tổng cộng 38 cm (`footL`) | nhẹ |
| phase | 0.27 | chân đang đứng mà trượt tổng cộng 31 cm (`toeL`) | nhẹ |

### `trum_02_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 1.95 | chân đang đứng mà trượt tổng cộng 32 cm (`footL`) | nhẹ |

### `trum_03`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| great3 | 1.38 | chân đang đứng mà trượt tổng cộng 34 cm (`footL`) | nhẹ |
| great5 | 0.00 | chân đang đứng mà trượt tổng cộng 50 cm (`footR`) | nhẹ |
| great6 | 2.47 | chân đang đứng mà trượt tổng cộng 57 cm (`footL`) | nhẹ |
| great7 | 3.62 | chân đang đứng mà trượt tổng cộng 42 cm (`footR`) | nhẹ |
| great8 | 5.13 | chân đang đứng mà trượt tổng cộng 54 cm (`toeR`) | nhẹ |
| hit | 0.13 | khuỷu xòe 93° so với chỗ nó tự buông (tay phải) | nhẹ |
| idle | 1.20 | khuỷu xòe 78° so với chỗ nó tự buông (tay phải) | nhẹ |
| phase | 1.35 | chân đang đứng mà trượt tổng cộng 52 cm (`toeR`) | nhẹ |
| walk | 0.13 | khuỷu xòe 82° so với chỗ nó tự buông (tay phải) | nhẹ |

### `trum_03_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| great3 | 1.38 | chân đang đứng mà trượt tổng cộng 34 cm (`footL`) | nhẹ |
| great5 | 0.00 | chân đang đứng mà trượt tổng cộng 50 cm (`footR`) | nhẹ |
| great6 | 2.47 | chân đang đứng mà trượt tổng cộng 57 cm (`footL`) | nhẹ |
| great7 | 3.62 | chân đang đứng mà trượt tổng cộng 42 cm (`footR`) | nhẹ |
| great8 | 5.13 | chân đang đứng mà trượt tổng cộng 54 cm (`toeR`) | nhẹ |
| hit | 0.13 | khuỷu xòe 93° so với chỗ nó tự buông (tay phải) | nhẹ |
| idle | 1.20 | khuỷu xòe 78° so với chỗ nó tự buông (tay phải) | nhẹ |
| phase | 1.35 | chân đang đứng mà trượt tổng cộng 52 cm (`toeR`) | nhẹ |
| walk | 0.13 | khuỷu xòe 82° so với chỗ nó tự buông (tay phải) | nhẹ |

### `trum_04`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| great6 | 3.50 | chìm đất 10 cm (`jaw`) | nhẹ |

### `trum_05`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.75 | da hoặc vải bị kéo giãn 20 cm giữa `foreR` và `foreR` | nhẹ |
| great3 | 3.53 | chân đang đứng mà trượt tổng cộng 30 cm (`footR`) | nhẹ |
| great4 | 2.63 | da hoặc vải bị kéo giãn 21 cm giữa `foreR` và `foreR` | nhẹ |
| great4 | 5.33 | chân đang đứng mà trượt tổng cộng 42 cm (`footR`) | nhẹ |
| great5 | 0.00 | chân đang đứng mà trượt tổng cộng 30 cm (`footR`) | nhẹ |
| great6 | 0.00 | chân đang đứng mà trượt tổng cộng 44 cm (`toeR`) | nhẹ |
| great7 | 4.67 | chân đang đứng mà trượt tổng cộng 56 cm (`toeR`) | nhẹ |
| great8 | 1.23 | da hoặc vải bị kéo giãn 20 cm giữa `foreR` và `foreR` | nhẹ |
| great8 | 4.20 | chân đang đứng mà trượt tổng cộng 40 cm (`footR`) | nhẹ |
| howl | 1.12 | da hoặc vải bị kéo giãn 20 cm giữa `foreR` và `foreR` | nhẹ |
| phase | 1.48 | chân đang đứng mà trượt tổng cộng 49 cm (`toeR`) | nhẹ |

### `trum_05_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.75 | da hoặc vải bị kéo giãn 20 cm giữa `foreR` và `foreR` | nhẹ |
| great3 | 3.53 | chân đang đứng mà trượt tổng cộng 30 cm (`footR`) | nhẹ |
| great4 | 2.63 | da hoặc vải bị kéo giãn 21 cm giữa `foreR` và `foreR` | nhẹ |
| great4 | 5.33 | chân đang đứng mà trượt tổng cộng 42 cm (`footR`) | nhẹ |
| great5 | 0.00 | chân đang đứng mà trượt tổng cộng 30 cm (`footR`) | nhẹ |
| great6 | 0.00 | chân đang đứng mà trượt tổng cộng 44 cm (`toeR`) | nhẹ |
| great7 | 4.67 | chân đang đứng mà trượt tổng cộng 56 cm (`toeR`) | nhẹ |
| great8 | 1.23 | da hoặc vải bị kéo giãn 20 cm giữa `foreR` và `foreR` | nhẹ |
| great8 | 4.20 | chân đang đứng mà trượt tổng cộng 40 cm (`footR`) | nhẹ |
| howl | 1.12 | da hoặc vải bị kéo giãn 20 cm giữa `foreR` và `foreR` | nhẹ |
| phase | 1.48 | chân đang đứng mà trượt tổng cộng 49 cm (`toeR`) | nhẹ |

### `trum_06`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 0.50 | chân đang đứng mà trượt tổng cộng 46 cm (`toeL`) | nhẹ |

### `trum_06_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 0.50 | chân đang đứng mà trượt tổng cộng 46 cm (`toeL`) | nhẹ |

### `trum_07`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 0.00 | chân đang đứng mà trượt tổng cộng 31 cm (`toeL`) | nhẹ |
| attack1 | 2.00 | vũ khí xuyên người 7 cm (tay phải) | nhẹ |
| great4 | 3.83 | chân đang đứng mà trượt tổng cộng 33 cm (`toeR`) | nhẹ |
| great5 | 5.63 | cẳng tay hoặc bàn tay lún vào người 6 cm (tay trái) | nhẹ |

### `trum_07_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 1.97 | vũ khí xuyên người 8 cm (tay phải) | **nặng** |
| attack1 | 0.00 | chân đang đứng mà trượt tổng cộng 31 cm (`toeL`) | nhẹ |
| great4 | 3.83 | chân đang đứng mà trượt tổng cộng 33 cm (`toeR`) | nhẹ |
| great5 | 5.63 | cẳng tay hoặc bàn tay lún vào người 6 cm (tay trái) | nhẹ |

### `trum_09`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| great4 | 4.13 | chân đang đứng mà trượt tổng cộng 33 cm (`hpawL`) | nhẹ |
| great5 | 0.87 | chân đang đứng mà trượt tổng cộng 31 cm (`hpawR`) | nhẹ |
| phase | 1.38 | chân đang đứng mà trượt tổng cộng 52 cm (`hpawR`) | nhẹ |

### `trum_09_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 1.40 | chìm đất 15 cm (`gio1cL`) | nhẹ |
| great4 | 4.13 | chân đang đứng mà trượt tổng cộng 33 cm (`hpawL`) | nhẹ |
| great5 | 0.87 | chân đang đứng mà trượt tổng cộng 31 cm (`hpawR`) | nhẹ |
| phase | 1.38 | chân đang đứng mà trượt tổng cộng 52 cm (`hpawR`) | nhẹ |

### `trum_10`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 1.98 | vũ khí cắm xuống đất 25 cm (`itemR`) | nhẹ |
| attack2 | 1.53 | khuỷu xòe 112° so với chỗ nó tự buông (tay phải) | nhẹ |
| bao | 2.13 | khuỷu xòe 106° so với chỗ nó tự buông (tay trái) | nhẹ |
| blast | 0.00 | khuỷu xòe 123° so với chỗ nó tự buông (tay phải) | nhẹ |
| catch | 0.40 | khuỷu xòe 132° so với chỗ nó tự buông (tay phải) | nhẹ |
| chuong | 2.93 | vũ khí cắm xuống đất 13 cm (`itemR`) | nhẹ |
| khoa | 1.93 | khuỷu xòe 126° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_bat | 0.20 | khuỷu xòe 133° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_cui | 0.27 | khuỷu xòe 126° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_nghieng | 2.53 | khuỷu xòe 129° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_vo | 3.63 | khuỷu xòe 125° so với chỗ nó tự buông (tay phải) | nhẹ |
| roi | 1.73 | vũ khí cắm xuống đất 13 cm (`itemR`) | nhẹ |
| roi | 1.73 | khuỷu xòe 110° so với chỗ nó tự buông (tay trái) | nhẹ |
| tuoc | 0.37 | khuỷu xòe 119° so với chỗ nó tự buông (tay phải) | nhẹ |
| vanh | 0.63 | khuỷu xòe 132° so với chỗ nó tự buông (tay phải) | nhẹ |
| xoay | 1.68 | chân đang đứng mà trượt tổng cộng 161 cm (`toeL`) | nhẹ |

### `trum_10_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 1.98 | vũ khí cắm xuống đất 24 cm (`itemR`) | nhẹ |
| attack2 | 1.53 | khuỷu xòe 112° so với chỗ nó tự buông (tay phải) | nhẹ |
| bao | 2.13 | khuỷu xòe 106° so với chỗ nó tự buông (tay trái) | nhẹ |
| blast | 0.00 | khuỷu xòe 123° so với chỗ nó tự buông (tay phải) | nhẹ |
| catch | 0.40 | khuỷu xòe 132° so với chỗ nó tự buông (tay phải) | nhẹ |
| chuong | 2.93 | vũ khí cắm xuống đất 12 cm (`itemR`) | nhẹ |
| khoa | 1.93 | khuỷu xòe 126° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_bat | 0.20 | khuỷu xòe 133° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_cui | 0.27 | khuỷu xòe 126° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_nghieng | 2.53 | khuỷu xòe 129° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_vo | 3.63 | khuỷu xòe 125° so với chỗ nó tự buông (tay phải) | nhẹ |
| roi | 1.73 | vũ khí cắm xuống đất 12 cm (`itemR`) | nhẹ |
| roi | 1.73 | khuỷu xòe 110° so với chỗ nó tự buông (tay trái) | nhẹ |
| tuoc | 0.37 | khuỷu xòe 119° so với chỗ nó tự buông (tay phải) | nhẹ |
| vanh | 0.63 | khuỷu xòe 132° so với chỗ nó tự buông (tay phải) | nhẹ |
| xoay | 1.68 | chân đang đứng mà trượt tổng cộng 154 cm (`toeL`) | nhẹ |

## Chưa giao: Cai, đồng đội, dân làng

Không thấy lỗi: `anselm`, `bram`, `dan_0`, `dan_1`, `elen`, `gunnar`, `hien_gia`, `lai_buon`, `linh_ma`, `maud`, `nesta`, `npc_01`, `npc_03`, `npc_05`, `npc_08`, `npc_10`, `ta_cung_gai`, `ta_ky_si`, `ta_linh_khien`, `ta_tu_si_suong`, `tho_ren`.


### `cai`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| cut1 | 0.10 | khuỷu xòe 133° so với chỗ nó tự buông (tay trái) | nhẹ |
| dau_di | 1.33 | chân đang đứng mà trượt tổng cộng 45 cm (`footL`) | nhẹ |
| die_cung | 1.87 | chân đang đứng mà trượt tổng cộng 65 cm (`toeL`) | nhẹ |
| die_dao | 1.87 | chân đang đứng mà trượt tổng cộng 62 cm (`toeL`) | nhẹ |
| die_kiem | 1.87 | chân đang đứng mà trượt tổng cộng 64 cm (`toeL`) | nhẹ |
| die_nang | 1.87 | chân đang đứng mà trượt tổng cộng 62 cm (`toeL`) | nhẹ |
| die_tay | 1.87 | chân đang đứng mà trượt tổng cộng 67 cm (`toeL`) | nhẹ |
| diu_day | 3.48 | chân đang đứng mà trượt tổng cộng 39 cm (`footL`) | nhẹ |
| diu_den | 1.23 | khuỷu xòe 93° so với chỗ nó tự buông (tay trái) | nhẹ |
| diu_di | 1.15 | chân đang đứng mà trượt tổng cộng 56 cm (`footL`) | nhẹ |
| diu_ngoi | 1.13 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| diu_thu | 5.53 | khuỷu xòe 98° so với chỗ nó tự buông (tay trái) | nhẹ |
| dung_day | 0.48 | chân đang đứng mà trượt tổng cộng 66 cm (`toeL`) | nhẹ |
| dung_day_cung | 0.48 | chân đang đứng mà trượt tổng cộng 70 cm (`toeL`) | nhẹ |
| dung_day_dao | 0.48 | chân đang đứng mà trượt tổng cộng 61 cm (`toeL`) | nhẹ |
| dung_day_kiem | 0.48 | chân đang đứng mà trượt tổng cộng 63 cm (`toeL`) | nhẹ |
| dung_day_nang | 0.48 | chân đang đứng mà trượt tổng cộng 67 cm (`toeL`) | nhẹ |
| dung_day_tay | 0.48 | chân đang đứng mà trượt tổng cộng 66 cm (`toeL`) | nhẹ |
| phim_ghi | 0.37 | cẳng tay hoặc bàn tay lún vào người 5 cm (tay phải) | nhẹ |
| phim_mo_mat | 3.20 | khuỷu xòe 146° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_nam | 3.20 | khuỷu xòe 146° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_ngoi_day | 1.63 | khuỷu xòe 148° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_tinh | 2.80 | khuỷu xòe 146° so với chỗ nó tự buông (tay phải) | nhẹ |
| slam | 0.40 | cẳng tay hoặc bàn tay lún vào người 7 cm (tay trái) | nhẹ |
| slam | 0.95 | giật: `shinR` nhảy 8 cm trong một khung hình | nhẹ |
| smash | 0.50 | cẳng tay hoặc bàn tay lún vào người 5 cm (tay trái) | nhẹ |
| sneak | 0.32 | chân đang đứng mà trượt tổng cộng 52 cm (`footL`) | nhẹ |
| sneak_cung | 0.32 | chân đang đứng mà trượt tổng cộng 52 cm (`footL`) | nhẹ |
| sneak_dao | 0.32 | chân đang đứng mà trượt tổng cộng 52 cm (`footL`) | nhẹ |
| sneak_kiem | 0.32 | chân đang đứng mà trượt tổng cộng 52 cm (`footL`) | nhẹ |
| sneak_nang | 0.32 | chân đang đứng mà trượt tổng cộng 52 cm (`footL`) | nhẹ |
| stab | 0.60 | giật: `shinR` nhảy 9 cm trong một khung hình | nhẹ |
| sweep | 0.40 | cẳng tay hoặc bàn tay lún vào người 7 cm (tay trái) | nhẹ |
| thrust | 0.00 | giật: `shinR` nhảy 8 cm trong một khung hình | nhẹ |
| thrust | 0.35 | giật: `itemR` nhảy 34° trong một khung hình | nhẹ |

### `cai_tran`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| cut1 | 0.10 | khuỷu xòe 133° so với chỗ nó tự buông (tay trái) | nhẹ |
| dau_di | 1.33 | chân đang đứng mà trượt tổng cộng 45 cm (`footL`) | nhẹ |
| die_cung | 1.87 | chân đang đứng mà trượt tổng cộng 65 cm (`toeL`) | nhẹ |
| die_dao | 1.87 | chân đang đứng mà trượt tổng cộng 62 cm (`toeL`) | nhẹ |
| die_kiem | 1.87 | chân đang đứng mà trượt tổng cộng 64 cm (`toeL`) | nhẹ |
| die_nang | 1.87 | chân đang đứng mà trượt tổng cộng 68 cm (`toeL`) | nhẹ |
| die_tay | 1.87 | chân đang đứng mà trượt tổng cộng 67 cm (`toeL`) | nhẹ |
| diu_day | 3.08 | chân đang đứng mà trượt tổng cộng 38 cm (`footL`) | nhẹ |
| diu_di | 1.15 | chân đang đứng mà trượt tổng cộng 56 cm (`footL`) | nhẹ |
| diu_ngoi | 1.13 | chân đang đứng mà trượt tổng cộng 41 cm (`footL`) | nhẹ |
| dung_day | 0.48 | chân đang đứng mà trượt tổng cộng 66 cm (`toeL`) | nhẹ |
| dung_day_cung | 0.48 | chân đang đứng mà trượt tổng cộng 70 cm (`toeL`) | nhẹ |
| dung_day_cung | 0.50 | bàn chân chìm 5 cm | nhẹ |
| dung_day_dao | 0.48 | chân đang đứng mà trượt tổng cộng 66 cm (`toeL`) | nhẹ |
| dung_day_kiem | 0.48 | chân đang đứng mà trượt tổng cộng 67 cm (`toeL`) | nhẹ |
| dung_day_nang | 0.48 | chân đang đứng mà trượt tổng cộng 67 cm (`toeL`) | nhẹ |
| dung_day_nang | 0.50 | bàn chân chìm 5 cm | nhẹ |
| dung_day_tay | 0.48 | chân đang đứng mà trượt tổng cộng 66 cm (`toeL`) | nhẹ |
| phim_ghi | 0.37 | cẳng tay hoặc bàn tay lún vào người 4 cm (tay phải) | nhẹ |
| phim_mo_mat | 3.20 | khuỷu xòe 146° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_nam | 3.20 | khuỷu xòe 146° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_ngoi_day | 1.63 | khuỷu xòe 148° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_tinh | 2.80 | khuỷu xòe 146° so với chỗ nó tự buông (tay phải) | nhẹ |
| slam | 0.95 | giật: `shinR` nhảy 8 cm trong một khung hình | nhẹ |
| smash | 0.50 | cẳng tay hoặc bàn tay lún vào người 6 cm (tay trái) | nhẹ |
| sneak | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_cung | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_dao | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_kiem | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_nang | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| stab | 0.60 | giật: `shinR` nhảy 9 cm trong một khung hình | nhẹ |
| thrust | 0.00 | giật: `shinR` nhảy 8 cm trong một khung hình | nhẹ |
| thrust | 0.35 | giật: `itemR` nhảy 34° trong một khung hình | nhẹ |

### `carys_tam`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| diu_chay | 0.13 | chân đang đứng mà trượt tổng cộng 62 cm (`footL`) | nhẹ |
| diu_di | 1.18 | chân đang đứng mà trượt tổng cộng 40 cm (`toeL`) | nhẹ |

### `dan_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| idle | 1.20 | vũ khí cắm xuống đất 25 cm (`itemR`) | nhẹ |
| talk | 0.33 | vũ khí cắm xuống đất 26 cm (`itemR`) | nhẹ |
| walk | 0.10 | vũ khí cắm xuống đất 25 cm (`itemR`) | nhẹ |

### `edric`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| rise | 0.00 | chìm đất 17 cm (`hips`) | nhẹ |

### `lunet`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| idle | 1.43 | khuỷu xòe 72° so với chỗ nó tự buông (tay trái) | nhẹ |
| talk | 0.07 | khuỷu xòe 78° so với chỗ nó tự buông (tay trái) | nhẹ |

### `mari`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| diu_di | 1.18 | chân đang đứng mà trượt tổng cộng 40 cm (`ngonchanL`) | nhẹ |
| diu_thu | 3.18 | chân đang đứng mà trượt tổng cộng 50 cm (`ngonchanR`) | nhẹ |
| ngoi_cat | 0.00 | chìm đất 11 cm (`goiR`) | nhẹ |
| ngoi_cat_len | 0.00 | chìm đất 11 cm (`goiR`) | nhẹ |
| ngoi_cat_xuong | 1.47 | chìm đất 11 cm (`goiR`) | nhẹ |
| phim_do_day | 2.20 | chìm đất 11 cm (`goiR`) | nhẹ |

### `npc_02`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| idle | 3.20 | vũ khí xuyên người 4 cm (tay phải) | nhẹ |
| walk | 0.07 | khuỷu xòe 67° so với chỗ nó tự buông (tay phải) | nhẹ |

### `npc_04`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| work | 7.23 | chân đang đứng mà trượt tổng cộng 13 cm (`toeR`) | nhẹ |
| work | 7.30 | giật: `fingL` nhảy 8 cm trong một khung hình | nhẹ |

### `npc_06`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| walk | 0.10 | khuỷu xòe 75° so với chỗ nó tự buông (tay phải) | nhẹ |

### `npc_07`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| work | 0.93 | giật: `fing2R` nhảy 5 cm trong một khung hình | nhẹ |
| work | 7.97 | giật: `fing2R` nhảy 20° trong một khung hình | nhẹ |

### `npc_09`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| work | cả động tác | bàn tay phụ rời cán 7 cm (tay trái) | nhẹ |
| work | 1.57 | giật: `foreL` nhảy 9 cm trong một khung hình | nhẹ |
| work | 1.57 | giật: `armL` nhảy 22° trong một khung hình | nhẹ |

### `odo`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 0.27 | khuỷu xòe 137° so với chỗ nó tự buông (tay phải) | nhẹ |
| skill | 0.27 | khuỷu xòe 137° so với chỗ nó tự buông (tay phải) | nhẹ |

### `pip`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 0.57 | cẳng tay hoặc bàn tay lún vào người 5 cm (tay trái) | nhẹ |
| work | 1.80 | vũ khí cắm xuống đất 21 cm (`itemR`) | nhẹ |
