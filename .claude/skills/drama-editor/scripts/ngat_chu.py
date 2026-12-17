"""Xuống dòng tiếng Việt: không xé đôi từ ghép ("thời / gian", "chia / tay"), các dòng dài đều nhau, ưu tiên ngắt sau dấu câu và trước từ nối."""
JOIN = set("nhưng mà vì nên để thì và hay hoặc lại nếu khi lúc của với không như đang là tại vẫn mỗi cùng rồi còn".split())
GHEP = {tuple(q.split()) for q in """chia tay|thời gian|kế hoạch|tình yêu|người yêu|yêu thương|lắng nghe|suy nghĩ|điều tra|kiểm tra|tin tưởng|tin nhắn|điện thoại|mật khẩu|công việc|công tác|chuyển công|công sở|công ty|tương lai|gia đình|bạn bè|bạn trai|bạn gái|bình thường|tổn thương|quan trọng|trách nhiệm|chia sẻ|chủ động|thực hiện|thực sự|ghi nhớ|sắp xếp|quyết định|quần áo|tiền điện|đồ dùng|vấn đề|việc nhà|cơ hội|cố gắng|phát triển|sự nghiệp|mong muốn|lựa chọn|hy sinh|từ bỏ|từ chối|thăng chức|tăng lương|chăm sóc|cá nhân|xây dựng|chính mình|riêng tư|quyền riêng|tôn trọng|tài khoản|lịch sử|cuộc gọi|vị trí|yêu cầu|giải thích|lòng tin|niềm tin|tồn tại|nghi ngờ|lừa dối|bất an|nỗi sợ|áp lực|giám sát|phản bội|đồng nghĩa|bắt buộc|cặp đôi|chứng minh|cầu xin|níu kéo|xin lỗi|thử lòng|giới hạn|chịu đựng|liên tục|yên tâm|cuối cùng|lần cuối|cuộc cãi|cãi nhau|gặp nhau|xa nhau|với nhau|nhạy cảm|để bụng|trò đùa|câu đùa|lý do|thoải mái|mất mặt|trước mặt|mọi người|lòng tự|tự trọng|giấy phép|bên trong|cảm thấy|hai đứa|cưới nhau|trò chuyện|nói chuyện|câu chuyện|không thể|có thể|chưa bao|bao giờ|bao nhiêu|bao lâu|tại sao|tự theo|theo dõi|làm gì|cần gì|thế nào|như vậy|như thế|một mình|im lặng|cảm xúc|hạnh phúc|quan tâm|giải quyết|giải pháp|hiểu lầm|cần thiết|ranh giới|tình bạn|bạn thân|khác giới|bí mật|đồng nghiệp|áp đặt|tài chính|sòng phẳng|vui vẻ|mệt mỏi|buồn bã|giận dỗi|đối diện|thất vọng|hy vọng|cô đơn|xung quanh|mạng xã|xã hội|hôm nay|hôm qua|ngày mai|tháng trước|lần trước|lần sau|tuần trước|bắt đầu|trở thành|trở lại|lúc nào|lần nào|người khác|con gái|con trai|đúng chuyện|bây giờ|từ giờ|sau này|ngay khi|tám tiếng|ba năm|chẳng lẽ|yêu thích|tìm cách|đừng vội|vội hứa|ít nhất|nhà hàng|gọi món|trả tiền|chỉ vì|ngồi lại|của em|thấy rất|cảm thấy""".split("|")}
_s = lambda w: w.lower().strip(",.?!…:;“”\"")


def dinh(a, b):
    """1 nếu hai chữ liền nhau là một từ ghép, không nên tách."""
    return int(a[-1] not in ",.?!…:;" and (_s(a), _s(b)) in GHEP)


def xuong_dong(ws, do, rong, noi=1.1):
    """ws: danh sách chữ; do(chuỗi) → bề rộng; rong: bề rộng tối đa. Số dòng ít nhất có thể, rồi chọn cách ngắt đẹp nhất; buộc phải xé từ ghép thì cho dòng nới thêm 10 %."""
    n = len(ws); best = {0: (0, 0.0, [])}
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            s = " ".join(ws[i:j]); w = do(s)
            if w > rong and i < j - 1: break
            k, c, L = best[i]; c += (1 - min(1, w / rong)) ** 2
            if j < n: c += 1.6 * dinh(ws[j - 1], ws[j]) - .12 * (ws[j - 1][-1] in ",.?!;:") - .08 * (_s(ws[j]) in JOIN)
            if j not in best or (k + 1, c) < best[j][:2]: best[j] = (k + 1, c, L + [s])
    L = best[n][2] if n else [""]
    if noi > 1 and any(dinh(a.split()[-1], b.split()[0]) for a, b in zip(L, L[1:])): M = xuong_dong(ws, do, rong * noi, 1); L = M if len(M) <= len(L) else L
    return L
