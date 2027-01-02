# Mystic Seal (Huyền Ấn) – bản Unreal Engine 5.8

Map Seal Path dựng trong Blender (project `../mystic-seal`), đưa vào Unreal kèm nhân vật góc nhìn thứ ba để đi thử.

## Mở và chơi thử

1. Nhấp đúp `MysticSealUE.uproject`.
2. Bấm **Play** (`Alt + P`), rồi bấm chuột vào khung hình.

| Phím | Cầm kiếm khiên | Tay không |
| --- | --- | --- |
| `W A S D` | Chạy | Chạy |
| Giữ `F` | Chạy nhanh | Chạy nhanh |
| Giữ `Alt` trái | Đi bộ | Đi bộ |
| Bấm `F` | Lăn theo hướng đang đi, đứng yên thì nhảy lùi | Như bên |
| `Space` | Nhảy | Nhảy |
| Chuột trái | Chém nhẹ, bấm tiếp để nối chuỗi 4 đòn | Đấm thẳng trái, đấm thẳng phải, móc ngang trái, móc lên phải, đá. Bấm tiếp để nối đủ 5 đòn |
| `Shift` + chuột trái | Trọng kích. Giữ chuột để tụ lực, thả ra là chém | Đấm mạnh. Giữ chuột để tụ lực, thả ra là đấm |
| Chuột trái khi đang chạy nhanh, vừa lăn xong, đang ở trên không | Chém khi chạy, chém sau khi lăn, nhảy chém | Lao tới đấm, đấm móc lên sau khi lăn, nhảy đấm xuống |
| Giữ chuột phải | Giơ khiên, đi chậm quanh địch | |
| `Q` | Gạt đòn bằng khiên | |
| `E` | Húc khiên. Đứng gần thang thì leo thang | Leo thang |
| `W`, `S` khi đang trên thang | Leo lên, leo xuống. Giữ thêm `F` thì leo nhanh | Như bên |
| `X` | Cất kiếm khiên | Rút kiếm khiên |
| `C` | Ngồi rình, bấm lần nữa thì đứng dậy. Ngồi rồi vẫn đi được | Như bên |
| `1`, `2`, `3` | Đổi sang samurai, Hoang Hiệp, người mặc định ngay tại chỗ | Như bên |
| Chuột | Xoay góc nhìn | |
| `Shift + F1` | Lấy lại con trỏ chuột | |
| `Esc` | Dừng chơi | |

Cột **Tay không** là của samurai (bấm `X` để cất kiếm) và người mặc định. Hoang Hiệp vẫn dùng bộ cũ: đấm, đấm, đá và đấm mạnh.

## Thư mục

| Đường dẫn | Nội dung |
| --- | --- |
| `Content/SealPath/Maps/SealPath` | Level chính |
| `Content/SealPath/Map` | Mô hình, vật liệu, ảnh của map (nhập từ `seal_path.glb`) |
| `Content/SealPath/Blockers` | Tường và sàn vô hình chặn rơi vực |
| `Content/SealPath/VaCham` | Hình va chạm của đá: khối góc phẳng, không hiện ra. Nhìn thì đá mòn cạnh, nhưng chân nhân vật chạm vào khối phẳng này để không vướng mép vát nhỏ |
| `Content/SealPath/Sky` | Bầu trời, tia sáng, màn sương |
| `Content/SealPath/Gio` | Gió, cỏ rẽ và lá bay: vật liệu cỏ cây `MI_Gio_...`, lá `MI_LaBay`, bụi `MI_BuiBay`, Blueprint `BP_Gio` |
| `Content/SealPath/Co` | Cỏ từng sợi: 12 mẫu khóm trong `Mau`, vật liệu `M_SoiCo`, và các `FT_...` để quét cỏ bằng tay |
| `Content/NhanVat` | Samurai, Hoang Hiệp, người mặc định, bộ động tác và phím đánh, xem mục **Nhân vật** |
| `Content/DoVat/Thang` | Thang gỗ leo được và chòi canh, xem mục **Cầu thang và thang leo** |
| `Content/ThirdPerson` | Nhân vật mẫu của Unreal. Nhân vật của game kế thừa camera và phần làm mượt khi bước lên bậc từ đây, nên đừng xóa |
| `Scripts` | Script nhập map, nhập nhân vật, đặt thang và dựng ánh sáng |

## Nhân vật

Có ba nhân vật, đang chơi thì bấm số để đổi. Cả ba dựng trong Blender (`blender/nhan_vat` bên project Blender) và dùng chung bộ xương Manny, nên động tác nào cũng dùng lại được.

| Phím | Nhân vật | Cách dựng |
| --- | --- | --- |
| `1` | **Samurai**, nhân vật lúc bắt đầu chơi | Người mặc định mặc thêm bốn món đồ, cầm katana và khiên tròn |
| `2` | **Hoang Hiệp** | Một mô hình liền, làm trước khi có người mặc định |
| `3` | **Người mặc định** | Chưa mặc đồ, không có vũ khí. Nhân vật sau này là người này mặc đồ khác |

| Trong `Content/NhanVat` | Nội dung |
| --- | --- |
| `NguoiMacDinh/SKM_Nguoi`, `SKM_Toc` | Thân người và tóc |
| `NguoiMacDinh/BP_NguoiMacDinh` | Nhân vật chưa mặc đồ |
| `Samurai/SKM_Mu`, `SKM_Giap`, `SKM_Tay`, `SKM_Chan` | Bốn món đồ: mũ và khăn, giáp thân, tay, chân |
| `Samurai/SM_Kiem`, `SM_Khien` | Katana, khiên tròn có tay cầm ở giữa |
| `Samurai/BP_Samurai` | Người mặc định cộng bốn món đồ, kiếm và khiên |
| `HoangHiep/BP_HoangHiep` | Nhân vật: chỉ chọn mô hình, kiếm, khiên và chỗ đeo kiếm khiên |
| `HoangHiep/SKM_HoangHiep`, `SM_Kiem`, `SM_Khien` | Mô hình người, kiếm, khiên |
| `Chung/BP_NhanVatChung` | Cách đánh, lăn, đỡ, cất rút vũ khí. Nhân vật nào cũng là con của Blueprint này |
| `Chung/ABP_NhanVat` | Đứng, đi, chạy, nhảy, giơ khiên |
| `Chung/CR_BanChan` | Đặt bàn chân đúng mặt đất và mặt bậc |
| `Chung/DongTac` | Các động tác |
| `Chung/Phim` | Phím bấm, sửa trong `IMC_ChienDau` |

| Muốn đổi | Sửa ở đâu |
| --- | --- |
| Tốc độ chạy, chạy nhanh, đi khi giơ khiên | Mở `BP_Samurai` hoặc `BP_HoangHiep`, bấm **Class Defaults**, mục **Nhan vat**: `TocDoChay` (450), `TocDoNhanh` (680), `TocDoDo` (130), tính bằng cm/giây. Đổi nhiều thì chân sẽ trượt so với đất, vì bước chân chỉnh theo ba số này |
| Bộ động tác | Cùng chỗ đó: chọn `DangMoi` để dùng bộ `TN_` (samurai đang dùng: dáng theo ảnh chụp, kiếm chỉ ra trước, khiên cầm ở giữa), bỏ chọn là bộ cũ của Hoang Hiệp. Muốn so hai bộ trên cùng một nhân vật thì chỉ cần đổi ô này |
| Tốc độ khi ngồi rình | Cùng chỗ đó: `TocDoNgoi` (150) |
| Nhân vật lúc bắt đầu chơi | Mở `Content/ThirdPerson/Blueprints/BP_ThirdPersonGameMode`, đổi **Default Pawn Class**. Danh sách nhân vật cho phím số nằm ở `DanhSachNhanVat`, cùng chỗ |
| Đánh xong bao lâu thì hạ kiếm | Cùng chỗ đó: `GiayGiuThe` (Hoang Hiệp 1 giây, samurai 0,35 giây). Đứng không thì nhân vật thả lỏng. Vừa đánh, đỡ, lăn hoặc nhảy xong thì giữ thế thủ chừng này giây rồi bước chân hạ kiếm. Số 0 là hạ kiếm ngay. Tay không cũng vậy: đấm xong thì giữ hai nắm tay che mặt rồi mới buông tay |
| Bắt đầu game bằng tay không | Cùng chỗ đó, bỏ chọn `CoVuKhi` |
| Phím bấm | `Chung/Phim/IMC_ChienDau` |
| Lúc nào được nối đòn, được lăn | Trong `BP_NhanVatChung`, các ô `NoiDon`, `NoiLan` của nút **Dien**, tính theo khung (30 khung là 1 giây) |
| Độ nhảy cao | `BP_HoangHiep`, chọn **Character Movement**, ô **Jump Z Velocity** |
| Hình dáng, màu, động tác | Bên project Blender, rồi nhập lại như dưới đây |

**Thêm nhân vật mới bằng cách thay đồ:** chuột phải vào `BP_Samurai`, chọn **Duplicate**, mở bản vừa tạo rồi bấm **Class Defaults**. Năm món đồ và `AnDa` nằm ở mục **Do mac**, hai ô vũ khí ở mục **Nhan vat**:

| Ô | Chọn gì |
| --- | --- |
| `Toc`, `Mu`, `Giap`, `Tay`, `Chan` | Mô hình từng món. Để trống là không mặc món đó |
| `AnDa` | Tên các phần da bị đồ che kín, để da không lòi qua đồ. Xóa hết là hiện cả người |
| `MeshKiem`, `MeshKhien` | Vũ khí. Để trống thì nhân vật chỉ đánh tay không |

Sau đó thêm nhân vật vào `DanhSachNhanVat` trong `BP_ThirdPersonGameMode` để đổi sang được bằng phím số. Đồ mới dựng bên project Blender, xem mục **Nhân vật mới** trong README bên đó.

**Nhập lại sau khi sửa trong Blender:** đóng Unreal. Ở thư mục `blender/nhan_vat/hoang_hiep` bên project Blender, xuất mô hình bằng lệnh đầu, hoặc xuất động tác bằng lệnh sau (không ghi tên nào là xuất tất cả):

```powershell
python chay.py xuat_unreal.py
```

```powershell
python chay.py xuat_unreal.py --dong DanhManh TN_DanhManh
```

Tên có `TN_` là bản của samurai và người mặc định, tên không có là bản của Hoang Hiệp.

Rồi chạy `Scripts/nhan_vat.py` ở thư mục này để nhập vào. Với samurai và người mặc định thì xuất bằng `python chay.py lap_do.py --xuat` trong `blender/nhan_vat/samurai`, rồi thay `nhan_vat.py` ở lệnh dưới bằng `do_mac.py`. Chỉ sửa kiếm hoặc khiên thì đặt `$env:NV_BO="Samurai"; $env:NV_MON="kiem,khien"` trước để nhập nhanh hơn:

```powershell
& "D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\MysticSealUE.uproject" -run=pythonscript "-script=$("$PWD" -replace '\\','/')/Scripts/nhan_vat.py" -unattended
```

`Scripts/dieu_khien.py` là script đã dựng các Blueprint ở trên. Nó giữ nguyên Blueprint nào đang có, nên bạn cứ sửa thẳng trong Unreal.

**Chưa có:** máu và sát thương, nên đòn đánh chưa làm boss bị thương. Các động tác trúng đòn, chết, đâm chí mạng, đâm lén, phản đòn, nhặt đồ, uống bình, ngồi nghỉ đã có trong `Chung/DongTac` nhưng chưa gắn vào phím hay tình huống nào.

## Cầu thang và thang leo

**Cầu thang bậc:** không cần bấm gì. Nhân vật tự nhận ra bậc ở trước mặt, chuyển sang động tác lên hoặc xuống cầu thang và chỉnh bước cho bàn chân rơi vào giữa mặt bậc. Đánh, đỡ, lăn và nhảy trên cầu thang vẫn như trên đất bằng.

Động tác làm cho bậc **cao 20 cm, sâu 32 cm**, đúng cỡ cầu thang đá trong map. Cầu thang mới nên theo cỡ này. Bậc khác cỡ vẫn đi được, nhưng chân sẽ không rơi đúng giữa bậc.

**Thang leo:** map có một chòi canh gỗ với cái thang 12 thanh ở khoảng sân đổ nát giữa cầu gỗ và cầu dây, bên trái đường đi. Tới gần thì hiện chữ "E   Leo thang". Lên tới đỉnh, nhân vật tự trèo lên sàn; đứng trên sàn gần đầu thang rồi bấm `E` thì trèo xuống.

**Thêm thang ở chỗ khác:**

1. Kéo `Content/DoVat/Thang/BP_Thang` vào map, đặt sát mặt đất. Mũi tên đỏ chỉ về phía người leo.
2. Trong **Details**, mục **Thang**, chỉnh `SoBac` là số thanh ngang: số chẵn, ít nhất là 8. Thang tự dài ra theo.
3. Sàn trên đỉnh phải cao đúng (`SoBac` + 1) x 30 cm so với chân thang, mép sàn nằm sau thang 6 cm. Ví dụ 12 thanh thì sàn cao 3,9 m.

| Muốn đổi | Sửa ở đâu |
| --- | --- |
| Tốc độ đi bộ, lên xuống cầu thang | `BP_HoangHiep`, **Class Defaults**, mục **Nhan vat**: `TocDoDi` (140), `TocDoBacDi` (75), `TocDoBacChay` (330), `TocDoBacNhanh` (430), tính bằng cm/giây |
| Tốc độ leo thang | Cùng chỗ đó: `TocDoLeo` (1.35), `TocDoLeoNhanh` (2.1). Số 1 là tốc độ gốc của động tác |
| Chỗ đặt chòi canh và thang | Trong **Outliner**, thư mục `DoVat`: kéo `ChoiCanh` và `Thang_ChoiCanh` cùng lúc |
| Đèn ở chòi | `Den_ChoiCanh` (trong đèn lồng), `Den_ChanThang` (chân thang), ô **Intensity** |
| Màu gỗ, dây, sắt | `Content/DoVat/Thang/VatLieu/MI_...`, chỉnh `SangMau` |
| Hình dáng thang, chòi | `blender/do_vat/thang_go` bên project Blender |

Cập nhật map từ Blender không đụng tới chòi và thang. **Nhập lại mô hình thang sau khi sửa trong Blender:** đóng Unreal rồi chạy ở thư mục này:

```powershell
& "D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\MysticSealUE.uproject" -run=pythonscript "-script=$("$PWD" -replace '\\','/')/Scripts/thang.py" -unattended
```

## Gió và cỏ rẽ

Cỏ, bụi, dây leo, cờ rách và cây tự đung đưa. Khi nhân vật đi qua, cỏ và bụi thấp rung nhẹ và ngả nhẹ ra quanh chân, rồi dựng lại; nhân vật dừng thì cỏ thôi rung. Sân trước và cầu có gió nhẹ; qua cổng vườn, tới mỏm đá có tượng thì gió mạnh dần thành gió lớn, cây bị ghì theo từng cơn giật, lá khô và bụi bay ngang.

**Chỉnh mạnh nhẹ:** trong **Outliner** tìm `MS_Gio`, bấm vào đó, rồi ở khung **Details** mở mục **Gio**:

| Ô | Tác dụng | Giá trị |
| --- | --- | --- |
| `Suc Gio` | Sức gió của cả map | 0 là đứng yên, 1 là mặc định, 2 là mạnh nhất |
| `Gio Khu Tuong` | Khu tượng mạnh hơn phần còn lại mấy lần | 1 là bằng nhau, 2.2 là mặc định, 3 là bão |
| `Nhip Gio` | Gió nhanh hay chậm | 0.8 là chậm, 1.25 là mặc định, 1.8 là dồn dập |
| `Gat Co` | Độ rẽ của cỏ khi nhân vật đi qua | 0 là không rẽ, 1 là mặc định, 1.5 là mạnh nhất |
| `La Bay` | Lá và bụi bay ở khu tượng | 0 là không có, 1 là mặc định, 2 là dày nhất |

- **Muốn chỉ khu tượng mạnh hơn:** giữ `Suc Gio` = 1 rồi tăng `Gio Khu Tuong`. Hai số nhân với nhau tối đa là 4, nên khi `Suc Gio` = 2 thì tăng `Gio Khu Tuong` quá 2 không mạnh thêm.
- **Khi đổi `Nhip Gio`,** cây giật một cái rồi chạy bình thường. Đừng đổi số này bằng Blueprint trong lúc chơi; muốn gió nổi lên giữa trận thì đổi `Suc Gio` hoặc `Gio Khu Tuong`.

Chỉnh xong nhấn `Ctrl + S`. Các số này được giữ khi cập nhật map, và không liên quan tới `Suc gio`, `Gat co` trong Blender.

- **Muốn thấy gió khi chưa bấm Play:** bật **Realtime** ở khung 3D (`Ctrl + R`). Cỏ chỉ rẽ khi đang chơi.
- **Đừng xóa `MS_Gio`:** thiếu nó thì cỏ không rẽ nữa. Lỡ xóa thì chạy lại lệnh cập nhật với `-ChiDungCanh`.
- **Công thức gió** nằm ở biến `HLSL` trong `Scripts/gio.py`. Sửa xong thì chạy lệnh cập nhật với `-ChiDungCanh`. Nếu mở Unreal thấy cỏ cây màu xám và đứng yên thì công thức đang viết sai.
- **Lá bay** nằm trong `Scripts/la_bay.py`, chỉ hiện ở khu tượng. Lá nhiều hay ít còn tùy sức gió: `Suc Gio` nhân `Gio Khu Tuong` dưới 0.9 thì không có lá, từ 2.2 trở lên thì đủ lá.
- **Vật liệu mới cho cây cỏ:** hãy chép từ vật liệu có sẵn (`Bark`, `DryGrass`, `Plant...`) và giữ tên Blender tự đặt như `Bark.001`. Đặt tên khác hẳn thì vật đó sẽ đứng yên, lệnh cập nhật có dòng `CHU Y` báo.

## Cỏ từng sợi

Cỏ trong map là những sợi cỏ thật, trải thành bốn lớp:

| Tên | Là gì |
| --- | --- |
| `FT_Tham_1`..`3` | Sợi ngắn 7–21 cm, che kín mặt đất. Chỉ hiện trong khoảng 24 m quanh góc nhìn |
| `FT_Soi_1`..`4` | Sợi vừa 20–50 cm, lẫn vài sợi cao hơn |
| `FT_Cao_1`, `2` | Khóm cao 50–90 cm, có cọng mang bông |
| `FT_Bui_1`..`3` | Bụi nhỏ, sợi tỏa ra từ một gốc |

**Quét thêm hoặc xóa cỏ bằng tay**

1. Ở góc trên bên trái, đổi **Selection Mode** thành **Foliage** (phím tắt `Shift + 3`).
2. Bấm chọn các loại `FT_...` muốn quét trong danh sách. Nên chọn cả `Tham` lẫn `Soi` để có sợi thấp sợi cao.
3. Chọn **Paint** rồi giữ chuột trái quét lên mặt đất. Giữ thêm `Shift` khi quét thì xóa cỏ. Phím `[` và `]` thu nhỏ, phóng to cọ.
4. Đổi lại **Selection Mode** (`Shift + 1`), nhấn `Ctrl + Shift + S` để lưu hết.

Cỏ bạn quét thêm, và khóm bạn đã dời, xoay hay phóng to, được giữ khi cập nhật map; chỗ bạn đã xóa cỏ thì lần sau cũng không mọc lại. Muốn trả cỏ về đúng như trong Blender: đóng Unreal, xóa file `Content/SealPath/co_da_dat.ghi` rồi chạy lệnh cập nhật với `-ChiDungCanh`. Khi đó cỏ bạn quét bằng các loại `FT_...` có sẵn cũng mất.

- **Đổi màu cỏ:** mở `MI_SoiCo_Tham`, `_Soi`, `_Cao`, `_Bui` trong `Content/SealPath/Co`, tick ô `Sang` rồi chỉnh (1 là mặc định, lớn hơn là sáng hơn). Màu gốc, màu ngọn nằm ở biến `MAU_SAC` trong `Scripts/co_soi.py`.
- **Cho cỏ ngắn hiện xa hơn:** trong `MI_SoiCo_Tham`, tick ô `Het` rồi tăng lên (24 là mặc định, tính bằng mét), đồng thời tăng **Cull Distance** của `FT_Tham_1`..`3` cho khớp (2400 là 24 m). Càng xa càng nặng máy.
- **Nếu lệnh báo "Level SealPath va so co_da_dat.ghi khong cung mot lan cap nhat":** bạn đã trả lại riêng một file từ bản sao lưu. Hãy trả lại cả thư mục `Content/SealPath`.
- **Đổi chỗ mọc, chiều cao, độ dày:** sửa `blender/seal_path/blades.py` bên thư mục Blender.

## Boss 1: Quái Giáp

Boss đứng ở sân ấn trước tượng, quay mặt về phía người chơi đi tới. Hiện boss mới đứng thở, chưa biết đuổi hay đánh. Người chơi không đi xuyên qua thân, chân và khiên được; đao và các tay thì vẫn xuyên qua.

| Muốn đổi | Sửa ở đâu |
| --- | --- |
| Chỗ đứng, hướng nhìn | Trong **Outliner** chọn `Boss1_QuaiGiap` (thư mục `Boss`) rồi kéo, xoay |
| Kích thước | Số `CO_BOSS` trong `blender/boss/boss_1_quai_giap/khung.py` bên project Blender, xem mục **Kích thước hai boss** trong README bên đó |
| Độ sáng của đèn chiếu boss | Mở `Content/Boss/Boss1_QuaiGiap/BP_Boss1_QuaiGiap`, chọn `DenMat` (trước mặt), `DenVienLanh` (viền sau lưng) hoặc `DenCong` (ánh vàng phía cổng), chỉnh **Intensity**. Ba đèn này chỉ chiếu boss, không đổi ánh sáng của map |
| Độ sáng của một phần thân | Mở `Content/Boss/Boss1_QuaiGiap/VatLieu/MI_...`, chỉnh `SangMau` (lớn hơn là sáng hơn) |
| Than đỏ trong khe mai | Mở `Content/Boss/Boss1_QuaiGiap/VatLieu/MI_mai_trong`, chỉnh `SangLua` (0 là tắt) |
| Hình dáng, màu, động tác | `blender/boss/boss_1_quai_giap` bên project Blender |

**Cập nhật boss sau khi sửa trong Blender:** đóng Unreal, rồi chạy ở thư mục project này:

```powershell
& "D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\MysticSealUE.uproject" -run=pythonscript "-script=$PWD\Scripts\boss_1_quai_giap.py" -unattended -nullrhi
```

Lệnh này nhập lại mô hình, ảnh và động tác; chỗ đứng và `SangMau` bạn đã chỉnh được giữ nguyên. Riêng ba đèn và các khối chặn trong Blueprint trở về số ghi ở `DEN` và `CHAN` đầu file `Scripts/boss_1_quai_giap.py`, muốn giữ lâu dài thì sửa ở đó.

Mô hình, bộ xương và động tác được bỏ đi rồi nhập mới. Nếu sau này bạn dùng chúng ở Blueprint hay động tác khác, lệnh sẽ dừng lại và ghi tên các file đó, không xóa gì.

Lệnh cập nhật map không đụng tới boss.

## Sửa map trong Blender rồi cập nhật

Lưu file `.blend`, đóng Unreal, rồi chạy lệnh dưới. **Đừng mở lại Unreal cho tới khi thấy chữ `XONG`**: mở giữa chừng thì cỏ hiện thành tấm trắng, đá hiện ô ca rô, và lần cập nhật đó bị lỗi (bản cũ được trả lại, không mất gì).

```powershell
powershell -ExecutionPolicy RemoteSigned -File "D:\Develop\Game\MysticSealUE\Scripts\cap_nhat_map.ps1"
```

Lệnh này lấy hình, vật liệu, đèn, bầu trời và điểm xuất phát từ chính file `.blend` bạn vừa lưu.

- **Giữ nguyên:** những vật bạn tự đặt trong level, kể cả cây, đá, đèn bạn nhân bản từ map, cỏ tô bằng Foliage Mode, và vật liệu bạn tự tạo.
- **Bị thay mới:** các vật gốc của map, và các vật gốc tên `MS_...` (đèn, sương, bầu trời, điểm xuất phát). Đừng sửa tay những vật này trong Unreal, lần cập nhật sau sẽ mất, chỉ trừ các số trong mục **Gio** của `MS_Gio`. Vật liệu gốc trong `Content/SealPath/Map`, `Content/SealPath/Sky` và `Content/SealPath/Gio` cũng vậy: muốn chỉnh riêng thì chép ra `Content/CuaToi` rồi sửa bản chép.
- **Đừng nối Level Blueprint hay Sequencer vào vật của map** (ví dụ `DoorL`, `DoorR`), vì chỗ nối sẽ đứt sau mỗi lần cập nhật. Muốn làm cửa mở được thì tạo Blueprint riêng dùng lưới của cửa rồi đặt vào level.
- **Khi có lỗi hoặc bấm `Ctrl + C`:** bản cũ được tự động trả lại. Ba bản sao lưu gần nhất nằm ở `Saved/Backup`; muốn giữ lâu bản nào thì đổi tên thư mục đó.

**Sửa ở đâu?**

| Muốn đổi | Sửa trong |
| --- | --- |
| Hình khối, vật liệu, đèn, bầu trời, điểm xuất phát (`PlayerStart`) | Blender |
| Sương, màu tia sáng, độ sáng chung (`EV`, tăng 1 là sáng gấp đôi) | `Scripts/dung_canh.py` |
| Sức gió, độ rẽ của cỏ, lá bay | `MS_Gio` trong level |

**Lưu ý khi sửa trong Blender**

- **Lối đi chính phải thông.** Nếu lệnh báo `WALK ... BLOCKED ... by X` thì vật `X` đang chắn đường: dời nó, lưu rồi chạy lại.
- **Cây cỏ mới** muốn đi xuyên qua được thì tên vật phải có chữ `Foliage`, ví dụ `BuiCoFoliage`. Các vật khác đều chặn người chơi.
- **Đừng đổi tên** các vật có sẵn và các đèn `Moon`, `PortalGlow`, `PortalGlowLow`, `TerraceSkyGlow`, vì script nhận chúng theo tên.
- **Muốn bỏ một vật thì xóa hẳn** (phím `X`). Ẩn bằng phím `H` hay biểu tượng con mắt thì vật vẫn sang Unreal.
- **Đổi màu vật liệu:** sửa ô Base Color. Nếu ô đó đang nối với ảnh thì chèn nút Mix Color, chọn Multiply, Factor = 1, rồi chỉnh màu ở ô còn lại. Các nút khác như Hue/Saturation, ColorRamp, Noise không sang được Unreal.
- **Vật rải bằng Geometry Nodes** cần nút Realize Instances ở cuối; hạt (particle) phải đổi thành lưới trước.

| Tùy chọn | Khi nào dùng |
| --- | --- |
| *(không thêm gì)* | Đã sửa hình trong Blender |
| `-ChiDungCanh` | Chỉ sửa đèn, bầu trời, điểm xuất phát trong Blender, hoặc số trong `Scripts/dung_canh.py` |
| `-BoQuaXuat` | Đã có sẵn file `.glb` mới |

## Cấu hình cho máy yếu

Project tắt Lumen, Nanite và Virtual Shadow Map vì card đồ họa 4 GB. Các dòng này nằm ở đầu mục `RendererSettings` trong `Config/DefaultEngine.ini`.

Bóng cỏ cây từ đèn điểm được giữ lại thay vì vẽ lại mỗi khung hình (`r.Shadow.CacheWPOPrimitives=1`), nhờ vậy có gió mà vẫn chạy khoảng 56–60 khung hình/giây ở cỡ gần Full HD. Bóng từ ánh trăng vẫn động theo gió.

Khử răng cưa dùng TSR ở mức nhẹ (`r.AntiAliasingMethod=4`). Cách cũ (`2`) nhanh hơn chút nhưng để lại vệt bạc sau lưng nhân vật khi chạy trước cỏ cây.

Bộ nhớ đệm của Unreal đặt ở `E:/UnrealEngine/DDC`. Đổi máy thì sửa dòng `DataPath` trong cùng file.
