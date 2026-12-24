# Lỗi chuyển động của mọi thân

Bài dò tự viết tệp này, đừng sửa bằng tay: `python3 tuyen/thu-chuyen-dong.py`. Chỉ dò lại thân mình vừa sửa: thêm tên, ví dụ `python3 tuyen/thu-chuyen-dong.py soi phu_01`.

Đã dò 75 thân, 770 động tác, 110171 khung hình: **284 lỗi, 37 lỗi nặng**. Số đo đã quy về người cao 1,7 m.

Máy chỉ đo được con số. Lỗi "nhẹ" có thể là cố ý (cú vung mạnh, con vật lết chân), nên xem hình rồi hãy sửa.

| Người sửa | Thân có lỗi | Nặng | Nhẹ |
|---|---|---|---|
| Quản lý 1 | 5 | 1 | 19 |
| Quản lý 2 | 7 | 6 | 18 |
| Quản lý 3 | 4 | 0 | 20 |
| Quản lý 4 | 6 | 10 | 32 |
| Chủ Tọa và họa sĩ (trùm chính) | 15 | 4 | 96 |
| Chưa giao: Cai, đồng đội, dân làng | 14 | 16 | 62 |

## Quản lý 1

Không thấy lỗi: `ky_si`.


### `cung_gai`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.50 | xác chìm dưới đất (11 phần trăm thân) | nhẹ |

### `linh_khien`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 0.33 | chân đang đứng mà trượt tổng cộng 69 cm (`toeL`) | nhẹ |
| die | 1.50 | xác chìm dưới đất (15 phần trăm thân) | nhẹ |

### `phu_01`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 0.20 | cẳng tay hoặc bàn tay lún vào người 5 cm (tay trái) | nhẹ |
| attack1 | 2.08 | chân đang đứng mà trượt tổng cộng 46 cm (`footL`) | nhẹ |
| attack2 | 0.67 | chân đang đứng mà trượt tổng cộng 53 cm (`footL`) | nhẹ |
| die | 1.50 | xác chìm dưới đất (26 phần trăm thân) | nhẹ |
| run | cả động tác | chân trượt trên đất, trung bình 0.8 m/s | nhẹ |
| run | 0.28 | bàn chân chìm 5 cm | nhẹ |

### `phu_02`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 0.20 | khuỷu xòe 94° so với chỗ nó tự buông (tay phải) | nhẹ |
| attack2 | 1.03 | bàn chân chìm 6 cm | nhẹ |
| attack3 | 1.50 | bàn chân chìm 5 cm | nhẹ |
| die | 2.00 | xác chìm dưới đất (26 phần trăm thân) | nhẹ |
| run | 0.30 | bàn chân chìm 10 cm | nhẹ |
| walk | 0.63 | bàn chân chìm 7 cm | nhẹ |

### `phu_03`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack3 | 2.32 | chân đang đứng mà trượt tổng cộng 626 cm (`leg1cL`) | **nặng** |
| attack2 | 0.50 | chìm đất 14 cm (`cpL`) | nhẹ |
| attack3 | cả động tác | `weed6_2` rung bần bật (10 lần mỗi giây) | nhẹ |
| die | 1.90 | xác chìm dưới đất (9 phần trăm thân) | nhẹ |
| stun | 0.73 | chìm đất 17 cm (`cpL`) | nhẹ |

## Quản lý 2

Không thấy lỗi: `ta_hon_lanh`.


### `hon_lanh`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.50 | chết rồi còn lơ lửng, chỗ thấp nhất cách đất 27 cm | **nặng** |
| die | 1.50 | hết động tác chết mà `fing2L` còn đang chạy 0.9 m/s rồi dừng khựng | nhẹ |

### `linh_xuong`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 1.28 | chân đang đứng mà trượt tổng cộng 73 cm (`toeR`) | nhẹ |
| attack2 | 0.43 | chân đang đứng mà trượt tổng cộng 81 cm (`toeL`) | nhẹ |
| die | 1.50 | xác chìm dưới đất (15 phần trăm thân) | nhẹ |

### `phu_04`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 0.83 | chìm đất 26 cm (`fingR`) | **nặng** |
| die | 1.70 | xác chìm dưới đất (38 phần trăm thân) | **nặng** |
| attack1 | 1.03 | da hoặc vải bị kéo giãn 17 cm giữa `hips` và `thighR` | nhẹ |
| attack2 | 0.37 | da hoặc vải bị kéo giãn 18 cm giữa `spine` và `spine` | nhẹ |
| attack3 | 0.58 | chìm đất 10 cm (`hips`) | nhẹ |
| howl | 1.07 | da hoặc vải bị kéo giãn 18 cm giữa `spine` và `spine` | nhẹ |
| rise | 0.22 | da hoặc vải bị kéo giãn 19 cm giữa `spine` và `spine` | nhẹ |

### `phu_05`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack3 | 1.63 | khuỷu xòe 167° so với chỗ nó tự buông (tay phải) | **nặng** |
| die | 1.50 | xác chìm dưới đất (29 phần trăm thân) | **nặng** |
| attack2 | 0.73 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| attack3 | 1.00 | chân đang đứng mà trượt tổng cộng 38 cm (`toeL`) | nhẹ |
| attack3 | 1.60 | vũ khí cắm xuống đất 11 cm (`itemR`) | nhẹ |
| howl | 0.25 | vũ khí cắm xuống đất 21 cm (`itemR`) | nhẹ |

### `phu_06`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 0.35 | chìm đất 11 cm (`hips`) | nhẹ |

### `ta_linh_xuong`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| howl | 1.30 | chân đang đứng mà trượt tổng cộng 120 cm (`toeL`) | **nặng** |
| attack1 | 0.72 | chân đang đứng mà trượt tổng cộng 42 cm (`toeL`) | nhẹ |
| attack2 | 0.80 | chân đang đứng mà trượt tổng cộng 58 cm (`toeL`) | nhẹ |
| attack2 | 0.85 | giật: `ixR` nhảy 14° trong một khung hình | nhẹ |

### `tu_si_suong`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.50 | xác chìm dưới đất (16 phần trăm thân) | nhẹ |

## Quản lý 3

Không thấy lỗi: `doi_do`, `ta_doi_do`, `ta_dom_lua`, `ta_qua_sat`.


### `dom_lua`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.40 | xác chìm dưới đất (13 phần trăm thân) | nhẹ |
| die | 1.40 | hết động tác chết mà `handL` còn đang chạy 0.4 m/s rồi dừng khựng | nhẹ |

### `phu_07`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 0.67 | chân đang đứng mà trượt tổng cộng 41 cm (`toeL`) | nhẹ |
| attack3 | 0.57 | chân đang đứng mà trượt tổng cộng 50 cm (`toeL`) | nhẹ |
| die | 1.50 | xác chìm dưới đất (15 phần trăm thân) | nhẹ |

### `phu_08`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 3.17 | cẳng tay hoặc bàn tay lún vào người 4 cm (tay phải) | nhẹ |
| attack2 | 1.03 | vũ khí xuyên người 6 cm (tay trái) | nhẹ |
| attack2 | 1.05 | chìm đất 11 cm (`q_head`) | nhẹ |
| attack3 | 1.90 | cẳng tay hoặc bàn tay lún vào người 4 cm (tay phải) | nhẹ |
| die | 1.75 | da hoặc vải bị kéo giãn 20 cm giữa `q_spine` và `q_armR` | nhẹ |
| idle | 1.57 | vũ khí xuyên người 5 cm (tay trái) | nhẹ |
| idle | 1.73 | cẳng tay hoặc bàn tay lún vào người 3 cm (tay trái) | nhẹ |
| idle | 2.10 | khuỷu xòe 88° so với chỗ nó tự buông (tay trái) | nhẹ |
| run | 0.10 | tay quay 28° trong một khung hình (tay trái) | nhẹ |
| run | 0.33 | vũ khí xuyên người 5 cm (tay trái) | nhẹ |
| stun | 1.75 | chìm đất 14 cm (`tr6`) | nhẹ |
| walk | 0.10 | vũ khí xuyên người 4 cm (tay trái) | nhẹ |
| walk | 0.37 | tay quay 29° trong một khung hình (tay trái) | nhẹ |
| walk | 0.40 | khuỷu xòe 72° so với chỗ nó tự buông (tay trái) | nhẹ |

### `qua_sat`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.27 | xác chìm dưới đất (19 phần trăm thân) | nhẹ |

## Quản lý 4

Không thấy lỗi: `ta_nhen_dem`, `ta_soi`.


### `coc_dam`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| run | cả động tác | chân trượt trên đất, trung bình 3.1 m/s | **nặng** |
| run | 0.23 | chìm đất 21 cm (`footR`) | **nặng** |
| walk | cả động tác | chân trượt trên đất, trung bình 1.2 m/s | **nặng** |
| walk | 0.40 | chìm đất 22 cm (`footR`) | **nặng** |
| attack1 | 0.47 | chìm đất 18 cm (`tongue4`) | nhẹ |
| run | 0.10 | tay quay 24° trong một khung hình (tay trái) | nhẹ |
| run | 0.20 | khuỷu xòe 105° so với chỗ nó tự buông (tay trái) | nhẹ |
| run | 0.63 | khựng ở chỗ lặp: `throat` đổi tốc độ đột ngột 2.8 m/s | nhẹ |

### `nhen_dem`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.30 | xác chìm dưới đất (40 phần trăm thân) | **nặng** |

### `phu_09`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 0.92 | chìm đất 24 cm (`bk8`) | **nặng** |

### `phu_10`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 2.28 | chân đang đứng mà trượt tổng cộng 167 cm (`toeL`) | **nặng** |
| dash | 0.23 | khuỷu xòe 172° so với chỗ nó tự buông (tay phải) | **nặng** |
| attack1 | 1.40 | khuỷu xòe 114° so với chỗ nó tự buông (tay trái) | nhẹ |
| cast | 0.27 | chân đang đứng mà trượt tổng cộng 49 cm (`toeL`) | nhẹ |
| cut1 | 0.10 | chân đang đứng mà trượt tổng cộng 47 cm (`footL`) | nhẹ |
| cut1 | 0.10 | khuỷu xòe 133° so với chỗ nó tự buông (tay trái) | nhẹ |
| cut2 | 0.12 | chân đang đứng mà trượt tổng cộng 47 cm (`footL`) | nhẹ |
| cut3 | 0.20 | chân đang đứng mà trượt tổng cộng 69 cm (`toeL`) | nhẹ |
| die | 1.50 | xác chìm dưới đất (6 phần trăm thân) | nhẹ |
| shoot | 0.90 | chân đang đứng mà trượt tổng cộng 30 cm (`footR`) | nhẹ |
| slam | 0.68 | chân đang đứng mà trượt tổng cộng 33 cm (`footL`) | nhẹ |
| slash1 | 0.17 | chân đang đứng mà trượt tổng cộng 47 cm (`footL`) | nhẹ |
| slash2 | 0.18 | chân đang đứng mà trượt tổng cộng 47 cm (`footL`) | nhẹ |
| smash | 0.43 | chân đang đứng mà trượt tổng cộng 59 cm (`toeL`) | nhẹ |
| smash | 0.50 | cẳng tay hoặc bàn tay lún vào người 6 cm (tay trái) | nhẹ |
| stab | 0.20 | chân đang đứng mà trượt tổng cộng 84 cm (`footL`) | nhẹ |
| sweep | 0.25 | chân đang đứng mà trượt tổng cộng 51 cm (`footL`) | nhẹ |
| swing | 0.33 | chân đang đứng mà trượt tổng cộng 55 cm (`footL`) | nhẹ |
| thrust | 0.15 | chân đang đứng mà trượt tổng cộng 86 cm (`toeL`) | nhẹ |
| volley | 0.88 | chân đang đứng mà trượt tổng cộng 41 cm (`toeL`) | nhẹ |
| walk | cả động tác | `sk5b` rung bần bật (10 lần mỗi giây) | nhẹ |

### `soi`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| run | cả động tác | chân trượt trên đất, trung bình 2.4 m/s | **nặng** |
| attack1 | 0.20 | chìm đất 9 cm (`hpawL`) | nhẹ |
| attack1 | 0.52 | chân đang đứng mà trượt tổng cộng 49 cm (`pawL`) | nhẹ |
| attack2 | 0.20 | chìm đất 11 cm (`hpawR`) | nhẹ |
| attack2 | 0.90 | chân đang đứng mà trượt tổng cộng 81 cm (`pawR`) | nhẹ |

### `ta_coc_dam`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| run | cả động tác | chân trượt trên đất, trung bình 2.0 m/s | **nặng** |
| attack2 | 0.80 | chìm đất 10 cm (`chest`) | nhẹ |
| howl | 1.03 | da hoặc vải bị kéo giãn 19 cm giữa `head` và `head` | nhẹ |
| idle | 2.13 | khuỷu xòe 67° so với chỗ nó tự buông (tay trái) | nhẹ |
| run | 0.38 | bàn chân chìm 6 cm | nhẹ |
| walk | 1.00 | khuỷu xòe 94° so với chỗ nó tự buông (tay trái) | nhẹ |

## Chủ Tọa và họa sĩ (trùm chính)

Không thấy lỗi: `trum_04_2`.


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
| phase | 1.52 | chân đang đứng mà trượt tổng cộng 98 cm (`toeL`) | **nặng** |
| attack1 | 0.45 | giật: `f_index_03_L` nhảy 6 cm trong một khung hình | nhẹ |
| attack1 | 1.95 | chân đang đứng mà trượt tổng cộng 38 cm (`footL`) | nhẹ |
| great3 | 4.78 | chân đang đứng mà trượt tổng cộng 47 cm (`toeL`) | nhẹ |
| great4 | 3.20 | chân đang đứng mà trượt tổng cộng 33 cm (`toeL`) | nhẹ |
| great5 | 0.00 | chân đang đứng mà trượt tổng cộng 49 cm (`toeL`) | nhẹ |
| great6 | 0.00 | chân đang đứng mà trượt tổng cộng 47 cm (`toeL`) | nhẹ |
| great8 | 6.82 | chân đang đứng mà trượt tổng cộng 34 cm (`toeL`) | nhẹ |

### `trum_02_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 1.95 | chân đang đứng mà trượt tổng cộng 32 cm (`footL`) | nhẹ |
| great3 | 4.78 | chân đang đứng mà trượt tổng cộng 39 cm (`toeL`) | nhẹ |
| great5 | 0.00 | chân đang đứng mà trượt tổng cộng 41 cm (`toeL`) | nhẹ |
| great6 | 0.00 | chân đang đứng mà trượt tổng cộng 39 cm (`toeL`) | nhẹ |
| phase | 1.52 | chân đang đứng mà trượt tổng cộng 85 cm (`toeL`) | nhẹ |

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
| howl | 1.12 | da hoặc vải bị kéo giãn 25 cm giữa `foreR` và `foreR` | nhẹ |
| idle | 0.00 | da hoặc vải bị kéo giãn 16 cm giữa `foreR` và `foreR` | nhẹ |
| walk | 0.25 | da hoặc vải bị kéo giãn 16 cm giữa `foreR` và `foreR` | nhẹ |

### `trum_06`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 0.50 | chân đang đứng mà trượt tổng cộng 46 cm (`toeL`) | nhẹ |

### `trum_07`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | 1.97 | vũ khí xuyên người 8 cm (tay phải) | **nặng** |
| attack1 | 0.00 | chân đang đứng mà trượt tổng cộng 31 cm (`toeL`) | nhẹ |
| walk | 0.47 | vũ khí xuyên người 5 cm (tay phải) | nhẹ |

### `trum_08`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 0.83 | chân đang đứng mà trượt tổng cộng 51 cm (`toeL`) | nhẹ |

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
| vanh | 2.00 | khuỷu xòe 179° so với chỗ nó tự buông (tay phải) | **nặng** |
| attack1 | 1.98 | vũ khí cắm xuống đất 25 cm (`itemR`) | nhẹ |
| attack2 | 1.53 | khuỷu xòe 109° so với chỗ nó tự buông (tay phải) | nhẹ |
| attack3 | 0.00 | chân đang đứng mà trượt tổng cộng 33 cm (`toeL`) | nhẹ |
| bao | 2.07 | chân đang đứng mà trượt tổng cộng 76 cm (`toeL`) | nhẹ |
| bao | 2.13 | khuỷu xòe 106° so với chỗ nó tự buông (tay trái) | nhẹ |
| blast | 0.00 | khuỷu xòe 123° so với chỗ nó tự buông (tay phải) | nhẹ |
| blast | 1.78 | chân đang đứng mà trượt tổng cộng 30 cm (`toeL`) | nhẹ |
| buoc | 1.87 | chân đang đứng mà trượt tổng cộng 33 cm (`toeL`) | nhẹ |
| catch | 0.30 | khuỷu xòe 132° so với chỗ nó tự buông (tay phải) | nhẹ |
| chuong | 2.93 | vũ khí cắm xuống đất 13 cm (`itemR`) | nhẹ |
| chuong | 3.70 | chân đang đứng mà trượt tổng cộng 33 cm (`toeL`) | nhẹ |
| dam | 0.85 | chân đang đứng mà trượt tổng cộng 59 cm (`toeL`) | nhẹ |
| day | 2.68 | chân đang đứng mà trượt tổng cộng 53 cm (`toeL`) | nhẹ |
| die | 3.00 | hết động tác chết mà `momR` còn đang chạy 0.5 m/s rồi dừng khựng | nhẹ |
| khoa | 1.77 | chân đang đứng mà trượt tổng cộng 52 cm (`toeL`) | nhẹ |
| khoa | 1.93 | khuỷu xòe 127° so với chỗ nó tự buông (tay phải) | nhẹ |
| roi | 0.43 | khuỷu xòe 121° so với chỗ nó tự buông (tay phải) | nhẹ |
| roi | 0.58 | chân đang đứng mà trượt tổng cộng 44 cm (`toeL`) | nhẹ |
| roi | 1.73 | vũ khí cắm xuống đất 13 cm (`itemR`) | nhẹ |
| tram | 1.17 | chân đang đứng mà trượt tổng cộng 68 cm (`toeL`) | nhẹ |
| tuoc | 1.30 | khuỷu xòe 146° so với chỗ nó tự buông (tay phải) | nhẹ |
| tuoc | 2.05 | chân đang đứng mà trượt tổng cộng 36 cm (`toeL`) | nhẹ |
| vanh | 2.25 | chân đang đứng mà trượt tổng cộng 40 cm (`toeL`) | nhẹ |
| xoay | 1.67 | chân đang đứng mà trượt tổng cộng 483 cm (`toeL`) | nhẹ |

### `trum_10_2`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| vanh | 2.00 | khuỷu xòe 179° so với chỗ nó tự buông (tay phải) | **nặng** |
| attack1 | 1.98 | vũ khí cắm xuống đất 24 cm (`itemR`) | nhẹ |
| attack2 | 1.53 | khuỷu xòe 109° so với chỗ nó tự buông (tay phải) | nhẹ |
| attack3 | 0.00 | chân đang đứng mà trượt tổng cộng 31 cm (`toeL`) | nhẹ |
| bao | 2.07 | chân đang đứng mà trượt tổng cộng 73 cm (`toeL`) | nhẹ |
| bao | 2.13 | khuỷu xòe 106° so với chỗ nó tự buông (tay trái) | nhẹ |
| blast | 0.00 | khuỷu xòe 123° so với chỗ nó tự buông (tay phải) | nhẹ |
| buoc | 1.87 | chân đang đứng mà trượt tổng cộng 32 cm (`toeL`) | nhẹ |
| catch | 0.30 | khuỷu xòe 132° so với chỗ nó tự buông (tay phải) | nhẹ |
| chuong | 2.93 | vũ khí cắm xuống đất 12 cm (`itemR`) | nhẹ |
| chuong | 3.70 | chân đang đứng mà trượt tổng cộng 31 cm (`toeL`) | nhẹ |
| dam | 0.85 | chân đang đứng mà trượt tổng cộng 58 cm (`toeL`) | nhẹ |
| day | 2.68 | chân đang đứng mà trượt tổng cộng 51 cm (`toeL`) | nhẹ |
| die | 3.00 | hết động tác chết mà `momR` còn đang chạy 0.5 m/s rồi dừng khựng | nhẹ |
| khoa | 1.77 | chân đang đứng mà trượt tổng cộng 50 cm (`toeL`) | nhẹ |
| khoa | 1.93 | khuỷu xòe 127° so với chỗ nó tự buông (tay phải) | nhẹ |
| roi | 0.43 | khuỷu xòe 121° so với chỗ nó tự buông (tay phải) | nhẹ |
| roi | 0.58 | chân đang đứng mà trượt tổng cộng 42 cm (`toeL`) | nhẹ |
| roi | 1.73 | vũ khí cắm xuống đất 12 cm (`itemR`) | nhẹ |
| tram | 1.17 | chân đang đứng mà trượt tổng cộng 68 cm (`toeL`) | nhẹ |
| tuoc | 1.30 | khuỷu xòe 146° so với chỗ nó tự buông (tay phải) | nhẹ |
| tuoc | 2.05 | chân đang đứng mà trượt tổng cộng 35 cm (`toeL`) | nhẹ |
| vanh | 2.25 | chân đang đứng mà trượt tổng cộng 38 cm (`toeL`) | nhẹ |
| xoay | 1.67 | chân đang đứng mà trượt tổng cộng 461 cm (`toeL`) | nhẹ |

## Chưa giao: Cai, đồng đội, dân làng

Không thấy lỗi: `anselm`, `bram`, `dan_0`, `dan_1`, `elen`, `hien_gia`, `lai_buon`, `linh_ma`, `maud`, `npc_01`, `npc_03`, `npc_05`, `npc_08`, `npc_10`, `tho_ren`.


### `cai`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| bell_cung | 0.43 | cổ tay vặn 159° quanh cẳng tay (tay phải) | **nặng** |
| bell_dao | 0.73 | cổ tay vặn 172° quanh cẳng tay (tay trái) | **nặng** |
| bell_kiem | 0.47 | cổ tay vặn 162° quanh cẳng tay (tay trái) | **nặng** |
| bell_nang | 0.73 | cổ tay vặn 160° quanh cẳng tay (tay trái) | **nặng** |
| cut3 | 0.37 | cổ tay vặn 173° quanh cẳng tay (tay trái) | **nặng** |
| dash | 0.33 | khuỷu xòe 156° so với chỗ nó tự buông (tay phải) | **nặng** |
| run_dao | 0.20 | cổ tay vặn 179° quanh cẳng tay (tay trái) | **nặng** |
| run_kiem | 0.27 | cổ tay vặn 173° quanh cẳng tay (tay phải) | **nặng** |
| slash2 | 0.10 | cẳng tay hoặc bàn tay lún vào người 8 cm (tay phải) | **nặng** |
| slash2 | 0.20 | cổ tay vặn 177° quanh cẳng tay (tay phải) | **nặng** |
| stab | 0.26 | cổ tay vặn 181° quanh cẳng tay (tay phải) | **nặng** |
| sweep | 0.53 | cẳng tay hoặc bàn tay lún vào người 8 cm (tay phải) | **nặng** |
| swing | 0.67 | cẳng tay hoặc bàn tay lún vào người 8 cm (tay phải) | **nặng** |
| thrust | 0.29 | cổ tay vặn 185° quanh cẳng tay (tay phải) | **nặng** |
| bell_cung | 0.37 | khuỷu xòe 104° so với chỗ nó tự buông (tay phải) | nhẹ |
| bell_dao | 0.67 | khuỷu xòe 111° so với chỗ nó tự buông (tay trái) | nhẹ |
| bell_kiem | 0.63 | khuỷu xòe 106° so với chỗ nó tự buông (tay trái) | nhẹ |
| bell_nang | 0.33 | khuỷu xòe 104° so với chỗ nó tự buông (tay trái) | nhẹ |
| cut1 | 0.10 | khuỷu xòe 130° so với chỗ nó tự buông (tay trái) | nhẹ |
| cut1 | 0.23 | cổ tay vặn 143° quanh cẳng tay (tay phải) | nhẹ |
| cut2 | 0.10 | khuỷu xòe 135° so với chỗ nó tự buông (tay phải) | nhẹ |
| cut2 | 0.23 | cổ tay vặn 142° quanh cẳng tay (tay trái) | nhẹ |
| cut3 | 0.37 | khuỷu xòe 140° so với chỗ nó tự buông (tay phải) | nhẹ |
| idle_dao | 2.80 | khuỷu xòe 81° so với chỗ nó tự buông (tay phải) | nhẹ |
| raise | 0.63 | cổ tay vặn 149° quanh cẳng tay (tay phải) | nhẹ |
| run | 0.00 | khuỷu xòe 103° so với chỗ nó tự buông (tay trái) | nhẹ |
| run_cung | 0.27 | khuỷu xòe 97° so với chỗ nó tự buông (tay phải) | nhẹ |
| run_dao | 0.07 | khuỷu xòe 127° so với chỗ nó tự buông (tay phải) | nhẹ |
| run_dao | 0.50 | tay quay 24° trong một khung hình (tay trái) | nhẹ |
| shoot | 0.37 | khuỷu xòe 133° so với chỗ nó tự buông (tay phải) | nhẹ |
| sit_ground_up_kiem | 0.27 | khuỷu xòe 92° so với chỗ nó tự buông (tay phải) | nhẹ |
| slam | 0.40 | tay quay 45° trong một khung hình (tay phải) | nhẹ |
| slam | 0.70 | cẳng tay hoặc bàn tay lún vào người 7 cm (tay trái) | nhẹ |
| slam | 0.95 | giật: `shinR` nhảy 8 cm trong một khung hình | nhẹ |
| slash1 | 0.33 | cổ tay vặn 143° quanh cẳng tay (tay phải) | nhẹ |
| smash | 0.57 | cổ tay vặn 147° quanh cẳng tay (tay phải) | nhẹ |
| sneak | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_cung | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_dao | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_kiem | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_nang | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| stab | 0.06 | khuỷu xòe 95° so với chỗ nó tự buông (tay phải) | nhẹ |
| stab | 0.60 | giật: `shinR` nhảy 9 cm trong một khung hình | nhẹ |
| sweep | 0.20 | cổ tay vặn 143° quanh cẳng tay (tay phải) | nhẹ |
| sweep | 0.23 | khuỷu xòe 105° so với chỗ nó tự buông (tay trái) | nhẹ |
| swing | 0.60 | cổ tay vặn 129° quanh cẳng tay (tay phải) | nhẹ |
| talk_dao | 0.77 | khuỷu xòe 82° so với chỗ nó tự buông (tay trái) | nhẹ |
| thrust | 0.00 | giật: `shinR` nhảy 8 cm trong một khung hình | nhẹ |
| thrust | 0.13 | khuỷu xòe 111° so với chỗ nó tự buông (tay phải) | nhẹ |
| thrust | 0.30 | giật: `f_pinky_02_R` nhảy 22° trong một khung hình | nhẹ |
| volley | 0.43 | khuỷu xòe 136° so với chỗ nó tự buông (tay phải) | nhẹ |
| walk_dao | 0.33 | khuỷu xòe 78° so với chỗ nó tự buông (tay phải) | nhẹ |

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

### `gunnar`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack1 | cả động tác | bàn tay phụ rời cán 11 cm (tay trái) | **nặng** |
| skill | cả động tác | bàn tay phụ rời cán 11 cm (tay trái) | **nặng** |
| skill | 0.77 | vũ khí xuyên người 6 cm (tay phải) | nhẹ |

### `lunet`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| idle | 1.43 | khuỷu xòe 72° so với chỗ nó tự buông (tay trái) | nhẹ |
| talk | 0.07 | khuỷu xòe 78° so với chỗ nó tự buông (tay trái) | nhẹ |

### `mari`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| run | 0.00 | khuỷu xòe 103° so với chỗ nó tự buông (tay trái) | nhẹ |

### `nesta`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| idle | 1.20 | khuỷu xòe 68° so với chỗ nó tự buông (tay phải) | nhẹ |

### `npc_02`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| idle | 3.20 | vũ khí xuyên người 4 cm (tay phải) | nhẹ |
| walk | cả động tác | `sk0b` rung bần bật (12 lần mỗi giây) | nhẹ |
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
