# Tài liệu kiểm thử Markdown Translator

Chào mừng đến với hệ thống dịch thuật Markdown tự động.

## Phần 1: Kiểm thử Toán học (LaTeX)

Đây là phương trình toán học block:

$$
f(x) = \int_{-\infty}^{\infty} e^{-x^2} dx
$$

Và đây là phương trình inline: $E = mc^2$, nó nằm ngay giữa dòng này.

## Phần 2: Kiểm thử Bảng (Table)

Dưới đây là một bảng dữ liệu có chứa mã LaTeX và HTML:

| NHẬN DẠNG | Ngôn ngữ | Công thức toán | Trạng thái |
| --- | --- | --- | --- |
| 1 | Python | $O(N \log N)$ | \cellcolor{lightgray} Hoạt động tốt |
| 2 | C# | $O(1)$ | Đang chạy <br> ổn định |

## Phần 3: Kiểm thử Ngắt dòng (Line Breaking)

Đây là một câu rất dài có mục đích để thử nghiệm xem hệ thống có tự động bắt buộc nó phải đứng một mình trên một dòng đơn lẻ khi câu đó vượt quá giới hạn hai mươi từ theo nguyên tắc ngắt dòng hay không.

Câu ngắn 1. Câu ngắn 2. Câu ngắn 3. Câu ngắn 4. Tất cả các câu này đều ngắn.
Chúng ta sẽ xem chúng có gộp lại trên cùng một dòng tối đa 23 từ hay không.

## Phần 4: Từ điển loại trừ (Do Not Translate)

Khi dịch, các từ như API, OpenAI, Gemini, và HTML sẽ được đóng băng và không bị dịch sang tiếng Việt.
