# Lỗi chuyển động của mọi thân

Bài dò tự viết tệp này, đừng sửa bằng tay: `python3 tuyen/thu-chuyen-dong.py`. Chỉ dò lại thân mình vừa sửa: thêm tên, ví dụ `python3 tuyen/thu-chuyen-dong.py soi phu_01`.

Đã dò 80 thân, 881 động tác, 131950 khung hình: **274 lỗi, 43 lỗi nặng**. Số đo đã quy về người cao 1,7 m.

Máy chỉ đo được con số. Lỗi "nhẹ" có thể là cố ý (cú vung mạnh, con vật lết chân), nên xem hình rồi hãy sửa.

| Người sửa | Thân có lỗi | Nặng | Nhẹ |
|---|---|---|---|
| Quản lý 1 | 4 | 1 | 9 |
| Quản lý 2 | 7 | 5 | 22 |
| Quản lý 3 | 4 | 0 | 20 |
| Quản lý 4 | 6 | 10 | 31 |
| Chủ Tọa và họa sĩ (trùm chính) | 16 | 2 | 100 |
| Chưa giao: Cai, đồng đội, dân làng | 13 | 25 | 49 |

## Quản lý 1

Không thấy lỗi: `linh_khien`, `phu_03`.


### `cung_gai`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| walk | cả động tác | `sk5b` rung bần bật (10 lần mỗi giây) | nhẹ |

### `ky_si`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| die | 1.60 | xác chìm dưới đất (5 phần trăm thân) | nhẹ |

### `phu_01`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| hit | 0.08 | giật: `crowh` nhảy 47° trong một khung hình | **nặng** |
| die | 1.50 | xác chìm dưới đất (7 phần trăm thân) | nhẹ |
| run | cả động tác | chân trượt trên đất, trung bình 0.9 m/s | nhẹ |

### `phu_02`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack2 | 1.10 | bàn chân chìm 6 cm | nhẹ |
| attack3 | 1.50 | bàn chân chìm 5 cm | nhẹ |
| die | 2.00 | xác chìm dưới đất (10 phần trăm thân) | nhẹ |
| run | 0.30 | bàn chân chìm 9 cm | nhẹ |
| walk | 0.62 | bàn chân chìm 7 cm | nhẹ |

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
| attack2 | 0.83 | chìm đất 26 cm (`ngon2bR`) | **nặng** |
| die | 1.70 | xác chìm dưới đất (31 phần trăm thân) | **nặng** |
| attack1 | 0.25 | da hoặc vải bị kéo giãn 17 cm giữa `spine` và `spine` | nhẹ |
| attack2 | 0.37 | da hoặc vải bị kéo giãn 22 cm giữa `spine` và `spine` | nhẹ |
| attack3 | 0.58 | chìm đất 11 cm (`hips`) | nhẹ |
| hit | 0.20 | bàn chân chìm 6 cm | nhẹ |
| howl | 0.33 | chìm đất 9 cm (`hips`) | nhẹ |
| howl | 0.72 | da hoặc vải bị kéo giãn 18 cm giữa `spine` và `spine` | nhẹ |
| idle | 0.97 | bàn chân chìm 6 cm | nhẹ |
| rise | 0.22 | da hoặc vải bị kéo giãn 23 cm giữa `spine` và `spine` | nhẹ |
| run | 0.13 | bàn chân chìm 6 cm | nhẹ |
| stun | 1.30 | bàn chân chìm 6 cm | nhẹ |
| walk | 0.12 | bàn chân chìm 6 cm | nhẹ |

### `phu_05`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| attack3 | 1.63 | khuỷu xòe 167° so với chỗ nó tự buông (tay phải) | **nặng** |
| attack3 | 1.60 | vũ khí cắm xuống đất 11 cm (`itemR`) | nhẹ |
| howl | 0.25 | vũ khí cắm xuống đất 20 cm (`itemR`) | nhẹ |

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

Không thấy lỗi: `anselm`, `bram`, `dan_0`, `dan_1`, `elen`, `hien_gia`, `lai_buon`, `linh_ma`, `maud`, `nesta`, `npc_01`, `npc_03`, `npc_05`, `npc_08`, `npc_10`, `ta_cung_gai`, `ta_ky_si`, `ta_linh_khien`, `ta_tu_si_suong`, `tho_ren`.


### `cai`

| Động tác | Giây | Lỗi | Mức |
|---|---|---|---|
| dash | 0.23 | khuỷu xòe 172° so với chỗ nó tự buông (tay phải) | **nặng** |
| die_cung | 2.00 | chân đang đứng mà trượt tổng cộng 107 cm (`toeL`) | **nặng** |
| die_dao | 2.07 | chân đang đứng mà trượt tổng cộng 105 cm (`toeL`) | **nặng** |
| die_kiem | 1.77 | khuỷu xòe 175° so với chỗ nó tự buông (tay phải) | **nặng** |
| die_kiem | 2.07 | chân đang đứng mà trượt tổng cộng 107 cm (`toeL`) | **nặng** |
| die_nang | 2.07 | chân đang đứng mà trượt tổng cộng 106 cm (`toeL`) | **nặng** |
| die_tay | 2.07 | chân đang đứng mà trượt tổng cộng 107 cm (`toeL`) | **nặng** |
| dung_day | 0.32 | chân đang đứng mà trượt tổng cộng 106 cm (`toeL`) | **nặng** |
| dung_day_cung | 0.32 | chân đang đứng mà trượt tổng cộng 106 cm (`toeL`) | **nặng** |
| dung_day_dao | 0.32 | chân đang đứng mà trượt tổng cộng 105 cm (`toeL`) | **nặng** |
| dung_day_kiem | 0.32 | chân đang đứng mà trượt tổng cộng 106 cm (`toeL`) | **nặng** |
| dung_day_nang | 0.32 | chân đang đứng mà trượt tổng cộng 105 cm (`toeL`) | **nặng** |
| dung_day_tay | 0.32 | chân đang đứng mà trượt tổng cộng 106 cm (`toeL`) | **nặng** |
| phim_dung_len | 1.57 | cẳng tay hoặc bàn tay lún vào người 8 cm (tay phải) | **nặng** |
| phim_mo_mat | 3.17 | khuỷu xòe 162° so với chỗ nó tự buông (tay phải) | **nặng** |
| phim_nam | 3.20 | khuỷu xòe 162° so với chỗ nó tự buông (tay phải) | **nặng** |
| phim_ngoi_day | 0.00 | khuỷu xòe 161° so với chỗ nó tự buông (tay phải) | **nặng** |
| phim_tinh | 2.80 | khuỷu xòe 162° so với chỗ nó tự buông (tay phải) | **nặng** |
| slam | 0.75 | giật: `f_pinky_02_L` nhảy 69° trong một khung hình | **nặng** |
| sweep | 0.53 | cẳng tay hoặc bàn tay lún vào người 10 cm (tay trái) | **nặng** |
| swing | 0.70 | cẳng tay hoặc bàn tay lún vào người 8 cm (tay phải) | **nặng** |
| thrust | 0.15 | giật: `f_index_02_R` nhảy 107° trong một khung hình | **nặng** |
| cut1 | 0.10 | khuỷu xòe 133° so với chỗ nó tự buông (tay trái) | nhẹ |
| dau_di | 1.33 | chân đang đứng mà trượt tổng cộng 45 cm (`footL`) | nhẹ |
| die_kiem | 1.67 | cẳng tay hoặc bàn tay lún vào người 6 cm (tay phải) | nhẹ |
| diu_day | 3.08 | chân đang đứng mà trượt tổng cộng 38 cm (`footL`) | nhẹ |
| diu_di | 1.15 | chân đang đứng mà trượt tổng cộng 56 cm (`footL`) | nhẹ |
| diu_ngoi | 1.13 | chân đang đứng mà trượt tổng cộng 48 cm (`footL`) | nhẹ |
| dung_day | 0.17 | chìm đất 9 cm (`f_index_03_L`) | nhẹ |
| dung_day_cung | 0.17 | chìm đất 9 cm (`f_index_03_L`) | nhẹ |
| dung_day_tay | 0.17 | chìm đất 9 cm (`f_index_03_L`) | nhẹ |
| phim_dung_len | 1.43 | khuỷu xòe 126° so với chỗ nó tự buông (tay phải) | nhẹ |
| phim_ghi | 0.37 | cẳng tay hoặc bàn tay lún vào người 5 cm (tay phải) | nhẹ |
| phim_mo_mat | 3.00 | chìm đất 11 cm (`chest`) | nhẹ |
| phim_nam | 3.30 | chìm đất 11 cm (`chest`) | nhẹ |
| phim_ngoi_day | 0.00 | chìm đất 10 cm (`chest`) | nhẹ |
| phim_tinh | 2.83 | chìm đất 10 cm (`chest`) | nhẹ |
| slam | 0.40 | cẳng tay hoặc bàn tay lún vào người 7 cm (tay trái) | nhẹ |
| slam | 0.95 | giật: `shinR` nhảy 8 cm trong một khung hình | nhẹ |
| smash | 0.50 | cẳng tay hoặc bàn tay lún vào người 5 cm (tay trái) | nhẹ |
| sneak | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_cung | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_dao | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_kiem | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| sneak_nang | 0.32 | chân đang đứng mà trượt tổng cộng 50 cm (`footL`) | nhẹ |
| stab | 0.60 | giật: `shinR` nhảy 9 cm trong một khung hình | nhẹ |
| thrust | 0.00 | giật: `shinR` nhảy 8 cm trong một khung hình | nhẹ |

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
| diu_ngoi | 3.43 | cẳng tay hoặc bàn tay lún vào người 10 cm (tay trái) | **nặng** |
| diu_day | 1.43 | chân đang đứng mà trượt tổng cộng 30 cm (`ngonchanR`) | nhẹ |
| diu_di | 1.18 | chân đang đứng mà trượt tổng cộng 40 cm (`ngonchanL`) | nhẹ |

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
| walk | cả động tác | `sk0b` rung bần bật (10 lần mỗi giây) | nhẹ |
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
