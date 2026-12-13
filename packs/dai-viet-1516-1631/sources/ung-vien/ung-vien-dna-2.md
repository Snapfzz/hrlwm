# Ứng viên nguồn công cộng (DNA) vòng 2: Đông Nam Á và phương Tây, 1516–1631

Tệp dữ liệu: `ung-vien-dna-2.tsv` (cùng thư mục). Vòng 1: `ung-vien-dna.md` và `.tsv`, không sửa.

Quy ước: chỉ liệt kê URL đã mở bằng WebFetch, WebSearch hoặc curl. Mục nào chỉ thấy trong kết quả tìm kiếm được ghi rõ "chưa mở". Không tải file trên vài MB (đã kiểm kích thước qua header trước khi tải). Các ngày mất của tác giả lấy từ trí nhớ hoặc kết quả tìm kiếm, đều đánh dấu "cần kiểm".

## Đã xác nhận (đã mở, có văn bản)

| Mã | Nguồn | Đã kiểm | Trích dẫn từ khóa (3–8 chữ) |
|---|---|---|---|
| DNA-03 | Cocks, Diary vol. I, Gutenberg #46803 (vòng 1) | Đã đọc ở vòng 1, giữ nguyên | "Cochinchina" (1615) |
| DNA-04 | Blair & Robertson vol. XVI, Gutenberg #15157, https://www.gutenberg.org/files/15157/15157.txt | Đã tải (579 KB) và đếm từ khóa: 28 dòng khớp cochin/tunquin/tonquin/champa/cambodia/camboja | Chưa trích đoạn riêng |
| DNA-05 | Morga, History of the Philippine Islands (Robertson), vol. 1–2, Gutenberg #7001, https://www.gutenberg.org/files/7001/7001-8.txt | Đã tải (913 KB), đọc được văn bản: 41 dòng "cochin" | "the kingdom of Cochinchina, where the king of Tunquin" (dòng 1541); "Camboja and then to seize the kingdom of Champan" (dòng 378) |
| DNA-06 | Cocks, Diary vol. II (1618–1619), Gutenberg #48012, https://www.gutenberg.org/cache/epub/48012/pg48012.txt | Đã tải (744 KB), đọc được văn bản: 50 dòng "cochin" | "for Cochinchina." (dòng 229); "Syam, Camboia, and Champa." (dòng 695) |
| DNA-07 | Morga, bản Stanley, Hakluyt 1868, *The Philippine islands, Moluccas, Siam, Cambodia, Japan, and China*, archive.org `philippineislan00stangoog` (djvu.txt, https://archive.org/stream/philippineislan00stangoog/philippineislan00stangoog_djvu.txt) | Đã mở OCR (1,1 MB), có văn bản thật, khoảng 32 dòng "cochin" | "Cambodia, Champa, Cochin-China," ; "Cochinchina, where it" |
| DNA-08 | Pires, *Suma oriental* (Cortesão, Hakluyt 1944), archive.org `McGillLibrary-136385-182` (djvu.txt, https://archive.org/stream/McGillLibrary-136385-182/136385_djvu.txt) | Đã mở OCR (969 KB), có văn bản, khoảng 97 dòng "cochin" | "Cambodia, Cochin-China [Cauchi"; "Cochin China" |

**Lưu ý bản quyền DNA-08:** Armando Cortesão (biên tập) mất năm 1977 theo trí nhớ, nên bản 1944 nhiều khả năng còn bản quyền. Chỉ dùng để nghiên cứu nội bộ, không trích dài. Cần kiểm trước khi dùng.

**Lưu ý DNA-05 và DNA-07:** cả hai đều là Morga nhưng khác bản dịch và năm (Robertson 1907 trên Gutenberg; Stanley 1868 Hakluyt trên archive.org). Đối chiếu được khi cần.

## Chỉ có ảnh quét, hoặc chưa đọc được văn bản

- **DNA-10, Sejarah Melayu (Or. 1703), Leiden**, https://digitalcollections.universiteitleiden.nl/view/item/1571194. Trang mục mở được và ghi "public domain", có OCR XML và TXT để tải. Chỉ mới xem trang mục, chưa mở OCR. Trang này chỉ có f194b–195a.
- **DNA-01 (Rhodes, Dictionarium 1651, Commons)**, https://upload.wikimedia.org/wikipedia/commons/4/41/Dictionarium_Annamiticum_Lusitanum_et_Latinum_%28low-resolution%29.pdf. Kích thước 29.195.491 byte (đo bằng header). Không tải. Chưa biết có lớp text hay không (vòng 1 ghi PDF ảnh, chưa xác minh).
- **DNA-08 (Pires)**: đã có văn bản, không thuộc nhóm này.

## Cập nhật cho DNA-01..04

- **DNA-01 Rhodes 1651 (từ điển).** Đã đo kích thước bản Commons: 29,2 MB. Không tải vì vượt ngưỡng vài MB. Nội dung chưa mở. Mức ưu tiên giữ nguyên.
- **DNA-02 Borri 1631/1633 (Cochin-China).** Không có văn bản đã xác minh.
  - EEBO-TCP A04899 (https://quod.lib.umich.edu/e/eebo/A04899.0001.001): HTTP 403 với WebFetch và curl (hai lần).
  - Liber Liber, PDF Ý (https://liberliber.classicistranieri.com/_autori/borri/relatione_della_nuova_missione/pdf/borri_relatione_della_nuova_missione.pdf): lỗi chứng chỉ hết hạn; curl không tải được.
  - BSB (URN bsb10567611): bị chặn bởi Anubis từ vòng 1.
  - Kết quả tìm kiếm ghi có bản Google Books và bản Complutense. Chưa mở.
  - Kết luận: Borri vẫn chưa có văn bản. Cần thử lại EEBO-TCP sau, hoặc tìm bản khác.
- **DNA-03 Cocks Vol. I.** Giữ nguyên. Đã có văn bản.
- **DNA-04 Blair & Robertson.** Vòng 1 mới đọc vol. IX. Vòng 2 đã kiểm vol. XVI (Gutenberg #15157): có văn bản, 28 dòng khớp từ khóa. Chưa trích đoạn riêng.

## Không tìm thấy hoặc không mở được

- **Rhodes, Histoire du royaume de Tunquin (1651, bản Albi).** Tìm trên Gallica, archive.org, e-rara: không có bản văn bản. Chỉ có mục lục trên bibliotheques-numeriques.defense.gouv.fr (chưa mở nội dung). Kết quả tìm kiếm có archive.org `pts_voyagesetmissions00reel` và `descriptiondelaf03leoa`, đều không phải bản này; chưa mở.
- **Mendes Pinto, Cogan 1653 (DNA-15).** EEBO-TCP trả 403. OTA (A50610) và BNP (bndigital.bnportugal.gov.pt, mục 91063) chỉ thấy trong kết quả tìm kiếm, chưa mở. Cần kiểm lại trước khi ghi là có văn bản.
- **Garnier, Chronique royale du Cambodge (JA 1871–72).** Không tìm được bản quét hay văn bản. Chỉ có trích dẫn thứ cấp (BEFEO 1980, Mak Phoeun) qua kết quả tìm kiếm, chưa mở.
- **Aymonier, History of Tchampa (1893).** Kết quả tìm kiếm ghi bản PDF trên tpsalomonreinach.mom.fr, chưa mở. Chưa xác nhận có văn bản.
- **Cabaton, Nouvelles Recherches sur les Chams (1901).** Kết quả tìm kiếm ghi bản PDF trên is.muni.cz (khóa học), chưa mở.
- **Couto, Décadas (Década 9).** Bản BSB VD18 12079030-001 ghi trong kết quả tìm kiếm, chưa mở. Chưa biết có đoạn Cochinchina hay Champa không.
- **Linschoten (Hakluyt 1885).** HathiTrust và BSB ghi trong kết quả tìm kiếm, chưa mở. Chưa xác nhận có Đàng Trong.
- **Floris (Hakluyt 1934).** Chỉ có ProQuest (giới hạn người dùng) và POD 2010. Không có bản mở.
- **Nithan Khun Borom.** Không có bản dịch Anh đầy đủ mở. Luận án Souneth Phothisane (UQ 1996) chưa tìm thấy bản mở. Bản kể lại trên seasite.niu.edu chưa xác minh đầy đủ.
- **Ayutthaya, Cushman 2000.** Có bản quyền (Siam Society), không mở. Bản rút gọn của Wyatt (JSS 1973) có trên thesiamsociety.org, chưa mở.
- **Van Vliet, Siam (JSS vol. 7, 1910, Ravenswaay).** PDF tồn tại (HTTP 200, 11,7 MB). Không tải vì vượt ngưỡng. Chưa đọc. Bản quyền cần kiểm.
- **Leyden, Malay Annals (1821).** Wellcome (works/r9gx3qq5) mở được trang nhưng nội dung trống khi WebFetch đọc. PDF iiif trả HTTP 405 khi HEAD. Kết quả tìm kiếm ghi Public Domain Mark. Chưa xác minh.
- **Dagh-Register (ANRI, vol. 4 và 5).** Kết quả tìm kiếm có trang sejarah-nusantara.anri.go.id/hathi4 và /hathi5. Chưa mở. Chưa tìm được bản Hagenaar riêng về Tonkin.
- **Purchas his Pilgrimes.** Archive.org `purchashispilgri00purc` là bản 1614 *Pilgrimage*, không phải *Pilgrimes*. Chưa xác nhận đoạn Adams hay Cochinchina.
- **Gaspar da Cruz (1569).** Bản gốc Évora và bản Hakluyt 1953 chỉ có trong danh mục. Không có văn bản mở đã xác nhận.
- **Pires, Champa và Cochinchina.** Đã có văn bản (DNA-08), nhưng xem lưu ý bản quyền ở trên.

Chưa tìm trong vòng này: Diogo do Couto (ngoài Década 9), João de Barros (Décadas, Cochinchina), Peter Floris (đã có kết quả), Hagenaar.

## Lưu ý bản quyền (tổng hợp)

- Gutenberg (DNA-03, 04, 05, 06): công cộng tại Hoa Kỳ. Vòng 1 đã nêu cần kiểm luật nước mình. Ngày mất của Robertson, Thompson và Morga cần kiểm.
- Archive.org Stanley 1868 (DNA-07): công cộng theo năm xuất bản. Vòng đời Stanley cần kiểm.
- Cortesão 1944 (DNA-08): nhiều khả năng còn bản quyền. Cần kiểm.
- Rhodes 1651, Borri 1631/1633, Mendes Pinto 1653, Couto, Linschoten, Leyden 1821: tác giả thời kỳ này đã mất lâu, nhưng bản dịch và ấn bản hiện đại có thể còn quyền. Cần kiểm từng bản.
- Floris (Hakluyt 1934) và Cushman (2000): có bản quyền.

## Ưu tiên gợi ý

1. **DNA-05 Morga (Robertson, Gutenberg #7001)**: văn bản đã xác nhận, trích được "Cochinchina" và "Tunquin" về 1590–1600.
2. **DNA-06 Cocks Vol. II (Gutenberg #48012)**: văn bản đã xác nhận, có nhiều dòng Cochinchina 1618–1619.
3. **DNA-07 Morga (Stanley 1868, archive.org)**: văn bản đã xác nhận, có "Cochin-China" và "Champa".
4. **DNA-02 Borri**: vẫn là ưu tiên số một về nội dung nhưng chưa có văn bản. Thử lại EEBO-TCP sau.
5. **DNA-14 Rhodes 1651 (Histoire)** và **DNA-15 Mendes Pinto**: cần văn bản, hiện đều chưa mở được.
6. **DNA-09 Leyden 1821 (Wellcome)** và **DNA-13 Dagh-Register (ANRI)**: có khả năng mở được, cần kiểm trực tiếp.
