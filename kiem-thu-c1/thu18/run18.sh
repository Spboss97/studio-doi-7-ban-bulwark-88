#!/bin/sh
APP="$1"
for c in T1_vet_bi_cat_khi_tiep_tuc T2_vet_bi_cat_o_specialist T3_dem_ho_so_khong_bang_chung T4_vet_hong_lam_sap_nghiem_thu T5_du_19_ho_so_hop_le T6_tiep_tuc_tu_boot M1_partial_rong M2_partial_du_co_sai_ma M3_partial_qua_co M4_may_chu_bo_qua_range M5_ban_sai_che_ban_dung M6_bao_du_tep_thieu M7_dut_mang_roi_tai_lai; do
  timeout 120 python3 -I "$(dirname "$0")/cases18.py" "$APP" "$c" 2>/tmp/err-$c.txt | tail -1
done
