import math

def topsis_score(user_skills, job_skills):
    """
    Tính điểm TOPSIS cho bộ kỹ năng của người dùng so với yêu cầu công việc.
    Ngoài ra, hàm này sẽ trả về top 3 kỹ năng người dùng cần cải thiện
    dựa trên khoảng cách giữa điểm của họ và điểm yêu cầu của công việc.

    user_skills: dict {tên_kỹ_năng: điểm_trung_bình_người_dùng}
                 Ví dụ: {"communication": 4, "teamwork": 3.5, ...}
    job_skills: dict {tên_kỹ_năng: điểm_yêu_cầu_công_việc}
                Ví dụ: {"communication": 5, "teamwork": 4, ...}

    Returns:
        tuple: (
            overall_topsis_score (float): Điểm TOPSIS tổng thể (0-1)
            recommended_skills_to_develop (list of tuples): Danh sách (tên kỹ năng, gap)
        )
    """

    # 1. Đồng bộ hóa các kỹ năng: chỉ xem xét các kỹ năng có trong cả user_skills và job_skills
    # Đảm bảo thứ tự kỹ năng nhất quán
    common_skills = sorted(list(set(user_skills.keys()) & set(job_skills.keys())))
    
    if not common_skills:
        # Nếu không có kỹ năng chung nào, không thể tính TOPSIS
        return 0.0, []

    num_criteria = len(common_skills)
    
    # Ma trận quyết định: chỉ có một "phương án" là bộ kỹ năng của người dùng
    # [ [điểm_comm_user, điểm_team_user, ..., điểm_skillN_user] ]
    decision_matrix = [
        [user_skills.get(skill, 0) for skill in common_skills]
    ]

    # Trọng số: điểm yêu cầu của công việc cho từng kỹ năng
    # Chúng ta sẽ chuẩn hóa trọng số để tổng bằng 1 sau này
    weights = [job_skills.get(skill, 1) for skill in common_skills]
    
    # Impacts (tác động): 1 cho lợi ích (càng cao càng tốt), -1 cho chi phí (càng thấp càng tốt)
    # Tất cả các kỹ năng đều là lợi ích
    impacts = [1] * num_criteria

    # --- TOPSIS Calculation ---

    # Bước 1: Chuẩn hóa ma trận quyết định (vector normalization)
    normalized_matrix = []
    
    # Tính mẫu số cho chuẩn hóa (sqrt của tổng bình phương các cột)
    denominator = [math.sqrt(sum(row[j]**2 for row in decision_matrix)) for j in range(num_criteria)]
    
    for row in decision_matrix:
        normalized_row = []
        for j in range(num_criteria):
            if denominator[j] != 0:
                normalized_row.append(row[j] / denominator[j])
            else:
                normalized_row.append(0) # Tránh chia cho 0
        normalized_matrix.append(normalized_row)

    # Bước 2: Xây dựng ma trận quyết định có trọng số
    weighted_normalized_matrix = []
    
    # Chuẩn hóa lại trọng số để tổng bằng 1
    total_weight = sum(weights)
    normalized_weights = [w / total_weight if total_weight > 0 else 0 for w in weights]

    for row in normalized_matrix:
        weighted_row = [row[j] * normalized_weights[j] for j in range(num_criteria)]
        weighted_normalized_matrix.append(weighted_row)

    # Bước 3: Xác định giải pháp lý tưởng dương (PIS) và lý tưởng âm (NIS)
    # Ở đây, PIS và NIS sẽ dựa trên giá trị của ma trận đã có trọng số
    # PIS sẽ là giá trị tốt nhất (max) cho mỗi tiêu chí
    # NIS sẽ là giá trị tệ nhất (min) cho mỗi tiêu chí
    
    # Vì chỉ có một phương án, PIS và NIS sẽ được xác định dựa trên
    # các giá trị lý tưởng mong muốn.
    # PIS: Điểm tối đa mong muốn (ví dụ: 5 sau khi đã chuẩn hóa và có trọng số)
    # NIS: Điểm tối thiểu mong muốn (ví dụ: 0 sau khi đã chuẩn hóa và có trọng số)

    # Tuy nhiên, trong TOPSIS chuẩn, PIS và NIS được xác định từ các giá trị cực trị
    # trong chính ma trận quyết định có trọng số.
    # Với chỉ một hàng (1 alternative), PIS và NIS sẽ chính là các giá trị max/min
    # của cột trong hàng đó, điều này làm TOPSIS không còn ý nghĩa.

    # Để TOPSIS có ý nghĩa hơn, chúng ta sẽ định nghĩa PIS và NIS dựa trên thang điểm tối đa/tối thiểu
    # và trọng số.

    # Giá trị chuẩn hóa tối đa có thể có là 1 (nếu user_skill là max và denominator là 1)
    # và sau đó nhân với trọng số.
    
    # PIS: Coi như người dùng đạt điểm 5 cho mọi kỹ năng yêu cầu của job (sau khi chuẩn hóa và có trọng số)
    # NIS: Coi như người dùng đạt điểm 0 cho mọi kỹ năng yêu cầu của job (sau khi chuẩn hóa và có trọng số)
    
    # Để tính PIS và NIS, chúng ta cần chuẩn hóa điểm 5 (max) và 0 (min)
    # theo cùng cách đã làm với decision_matrix.
    
    # Giả định ma trận quyết định lý tưởng sẽ là [5, 5, ..., 5] và [0, 0, ..., 0]
    ideal_max_row = [5 for _ in common_skills]
    ideal_min_row = [0 for _ in common_skills]

    # Chuẩn hóa row lý tưởng (max)
    normalized_ideal_max_row = []
    for j in range(num_criteria):
        if denominator[j] != 0:
            normalized_ideal_max_row.append(ideal_max_row[j] / denominator[j])
        else:
            normalized_ideal_max_row.append(0)
    
    # Chuẩn hóa row lý tưởng (min) - sẽ luôn là 0 nếu denominator != 0
    normalized_ideal_min_row = [0 for _ in common_skills] # (0 / denominator[j])
    
    # Weighted PIS và NIS
    # Weighted PIS (ideal_positive_solution)
    ideal_positive_solution = [normalized_ideal_max_row[j] * normalized_weights[j] for j in range(num_criteria)]
    # Weighted NIS (ideal_negative_solution)
    ideal_negative_solution = [normalized_ideal_min_row[j] * normalized_weights[j] for j in range(num_criteria)]


    # Bước 4: Tính khoảng cách Euclidean đến PIS và NIS
    distance_to_pis = [] # Khoảng cách từ phương án đến PIS
    distance_to_nis = [] # Khoảng cách từ phương án đến NIS

    for row in weighted_normalized_matrix: # Chỉ có một hàng (bộ kỹ năng người dùng)
        d_p = math.sqrt(sum((row[j] - ideal_positive_solution[j])**2 for j in range(num_criteria)))
        d_n = math.sqrt(sum((row[j] - ideal_negative_solution[j])**2 for j in range(num_criteria)))
        distance_to_pis.append(d_p)
        distance_to_nis.append(d_n)

    # Bước 5: Tính toán độ gần với giải pháp lý tưởng
    closeness_to_ideal = []
    for i in range(len(distance_to_pis)):
        if (distance_to_pis[i] + distance_to_nis[i]) != 0:
            closeness_to_ideal.append(distance_to_nis[i] / (distance_to_pis[i] + distance_to_nis[i]))
        else:
            closeness_to_ideal.append(0) # Tránh chia cho 0

    overall_topsis_score = closeness_to_ideal[0] if closeness_to_ideal else 0.0

    # --- Phần tìm top kỹ năng cần cải thiện (dựa trên gap) ---
    skill_gaps = []
    for skill in common_skills:
        user_val = user_skills.get(skill, 0)
        job_req = job_skills.get(skill, 0) # Lấy điểm yêu cầu từ job_skills

        if job_req > 0 and user_val < job_req:
            gap = job_req - user_val
            skill_gaps.append({"skill": skill, "gap": gap, "user_score": user_val, "required_score": job_req})
    
    # Sắp xếp theo gap giảm dần (kỹ năng cần cải thiện nhiều nhất lên đầu)
    skill_gaps.sort(key=lambda x: x["gap"], reverse=True)
    
    # Lấy top 3 kỹ năng cần cải thiện (có gap > 0)
    recommended_skills_to_develop = []
    for item in skill_gaps[:3]:
        recommended_skills_to_develop.append(
            (f"{item['skill'].replace('_', ' ').title()} (Bạn: {item['user_score']}/5, Yêu cầu: {item['required_score']}/5)", item['gap'])
        )

    return round(overall_topsis_score, 3), recommended_skills_to_develop