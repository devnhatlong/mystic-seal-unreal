# Mystic Seal (Huyền Ấn) – bản Unreal Engine 5.8

Map Seal Path dựng trong Blender (project `../mystic-seal`), đưa vào Unreal kèm nhân vật góc nhìn thứ ba để đi thử.

## Mở và chơi thử

1. Nhấp đúp `MysticSealUE.uproject`.
2. Bấm **Play** (`Alt + P`), rồi bấm chuột vào khung hình.

| Phím | Tác dụng |
| --- | --- |
| `W A S D` | Đi |
| Chuột | Xoay góc nhìn |
| `Space` | Nhảy |
| `Shift + F1` | Lấy lại con trỏ chuột |
| `Esc` | Dừng chơi |

## Thư mục

| Đường dẫn | Nội dung |
| --- | --- |
| `Content/SealPath/Maps/SealPath` | Level chính |
| `Content/SealPath/Map` | Mô hình, vật liệu, ảnh của map (nhập từ `seal_path.glb`) |
| `Content/SealPath/Blockers` | Tường và sàn vô hình chặn rơi vực |
| `Content/SealPath/VaCham` | Hình va chạm của đá: khối góc phẳng, không hiện ra. Nhìn thì đá mòn cạnh, nhưng chân nhân vật chạm vào khối phẳng này để không vướng mép vát nhỏ |
| `Content/SealPath/Sky` | Bầu trời, tia sáng, màn sương |
| `Content/SealPath/Gio` | Gió, cỏ rẽ và lá bay: vật liệu cỏ cây `MI_Gio_...`, lá `MI_LaBay`, bụi `MI_BuiBay`, Blueprint `BP_Gio` |
| `Content/ThirdPerson` | Nhân vật mẫu của Unreal |
| `Scripts` | Script nhập map và dựng ánh sáng |

## Gió và cỏ rẽ

Cỏ, bụi, dây leo, cờ rách và cây tự đung đưa. Cỏ và bụi thấp ngả ra quanh chân nhân vật, rồi dựng lại sau khi đi qua. Sân trước và cầu có gió nhẹ; qua cổng vườn, tới mỏm đá có tượng thì gió mạnh dần thành gió lớn, cây bị ghì theo từng cơn giật, lá khô và bụi bay ngang.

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

Bóng cỏ cây từ đèn điểm được giữ lại thay vì vẽ lại mỗi khung hình (`r.Shadow.CacheWPOPrimitives=1`), nhờ vậy có gió mà vẫn chạy khoảng 46–55 khung hình/giây ở cỡ gần Full HD. Bóng từ ánh trăng vẫn động theo gió.

Bộ nhớ đệm của Unreal đặt ở `E:/UnrealEngine/DDC`. Đổi máy thì sửa dòng `DataPath` trong cùng file.
