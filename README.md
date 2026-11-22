# NC OS (Next-Gen Cellular Operating System)
### Hệ Điều Hành Di Động Bảo Mật Lõi Dành Cho Raspberry Pi 5 8GB & QEMU x86_64

NC OS là phân phối hệ điều hành nhúng tối giản, tối ưu hóa cho thiết bị di động có phần cứng hỗ trợ AI cục bộ, áp dụng triết lý bảo mật **VectorGuard Enclave**:
- **Cô lập CPU Core 3 (`isolcpus=3`)**: Dành riêng 1 nhân CPU thuần túy chạy dịch vụ bảo mật `nc-vectorguard` (C++17, Fanotify, Heuristic Probe, Checksum SHA-256).
- **Giao diện ChatBox Dark Obsidian Minimalism**: Tỷ lệ di động 9:19.5, thiết kế phẳng tối giản kết hợp thẩm mỹ Windows Defender Dark & Gemini Blue Accent.
- **Dynamic Lockdown Mode**: Cơ chế phong tỏa ngay lập tức khi phát hiện hành vi khả nghi/xâm phạm phân vùng hạt nhân, chỉ giải trừ bằng **Mã PIN Tối Cao (Master PIN: 1337)** qua kênh IPC UDS socket nhị phân.

---

## Cấu trúc Dự án
- `br2-external/`: Cây ngoài Buildroot chuẩn `BR2_EXTERNAL` gồm defconfigs (`ncos_qemu_defconfig`, `ncos_rpi5_defconfig`), kernel fragments (`linux-fragment.config`), và rootfs overlay init scripts (`S99ncos`).
- `vectorguard-daemon/`: Khung dịch vụ bảo mật C++17 CMake chạy trên Core 3, lắng nghe `/tmp/vectorguard.sock`.
- `nc-phone-ui/`: Mã nguồn giao diện chính Dark Obsidian, bộ chuyển đổi Online/Offline LLM, Chat streaming và bàn phím giải mã Lockdown.
  - `nc-phone-ui/tests/mock_vg_server.py`: Giả lập VectorGuard Server để kiểm thử UI tức thì trên WSL2/Windows.
- `scripts/`: Bộ công cụ tự động hóa (`setup_env.sh`, `build_qemu.sh`, `build_rpi5.sh`).

---

## Hướng dẫn Kiểm thử Giao diện (Không cần chờ Buildroot)
Trên Windows / WSL2:
1. Mở Terminal 1 chạy Mock Server:
   ```bash
   python nc-phone-ui/tests/mock_vg_server.py
   ```
2. Mở Terminal 2 chạy ChatBox UI:
   ```bash
   python nc-phone-ui/main.py
   ```
3. Trên Terminal 1 bấm phím:
   - `1`: Trạng thái NORMAL (Khiên Xanh `#10B981`)
   - `2`: Trạng thái YELLOW (Cảnh báo Vàng `#F59E0B`)
   - `3`: Trạng thái RED (Phong tỏa khẩn cấp Dynamic Lockdown)
4. Trên màn hình Lockdown UI, nhập PIN `1337` và bấm `ENTER` để giải tỏa phiên làm việc.
