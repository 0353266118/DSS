from fastapi import FastAPI, Body, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import json, os
from typing import List, Dict, Any

# Giả sử topsis.py của bạn nằm cùng cấp với main.py hoặc trong một thư mục
# Ví dụ: from .topsis import topsis_score
# Nếu topsis.py nằm cùng thư mục, bạn có thể import trực tiếp
try:
    from .topsis import topsis_score # Thử import module topsis trong cùng package
except ImportError:
    # Nếu chạy script trực tiếp mà không phải qua package
    # Đảm bảo topsis.py nằm cùng thư mục hoặc trong PYTHONPATH
    from topsis import topsis_score 


app = FastAPI()

# Cho phép frontend gọi API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Đường dẫn tới thư mục gốc của dự án (nơi chứa main.py)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Đường dẫn tới thư mục frontend (giả sử nằm ngoài thư mục backend/api)
frontend_path = os.path.join(BASE_DIR, "..", "frontend")
data_path = os.path.join(BASE_DIR, "data")

# Serve file tĩnh (css, js)
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

@app.get("/")
async def serve_index():
    index_file_path = os.path.join(frontend_path, "index.html")
    if not os.path.exists(index_file_path):
        raise HTTPException(status_code=404, detail="Index file not found")
    return FileResponse(index_file_path)

@app.get("/api/questions")
async def get_questions():
    questions_file_path = os.path.join(data_path, "questions.json")
    if not os.path.exists(questions_file_path):
        raise HTTPException(status_code=404, detail="Questions data not found")
    with open(questions_file_path, "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/api/jobs")
async def get_jobs():
    jobs_file_path = os.path.join(data_path, "jobs.json")
    if not os.path.exists(jobs_file_path):
        raise HTTPException(status_code=404, detail="Jobs data not found")
    with open(jobs_file_path, "r", encoding="utf-8") as f:
        return json.load(f)

@app.post("/api/compute")
async def compute(data: Dict[str, Any] = Body(...)):
    full_name = data.get("fullName")
    university = data.get("university")
    job_position = data.get("job")
    user_answers = data.get("answers") # { "skill_name": avg_score, ... }

    if not all([full_name, university, job_position, user_answers]):
        raise HTTPException(status_code=400, detail="Missing required information")

    jobs_file_path = os.path.join(data_path, "jobs.json")
    if not os.path.exists(jobs_file_path):
        raise HTTPException(status_code=404, detail="Jobs data not found")

    with open(jobs_file_path, "r", encoding="utf-8") as f:
        all_jobs = json.load(f)
    
    # Tìm thông tin chi tiết của vị trí công việc đã chọn
    job_data = next((j for j in all_jobs if j["position"] == job_position), None)
    if not job_data:
        raise HTTPException(status_code=404, detail=f"Job position '{job_position}' not found")
    
    # --- Logic tính toán TOPSIS ---
    job_required_skills = job_data["skills"]
    
    # Chuẩn bị dữ liệu cho TOPSIS:
    # - `alternatives`: Ở đây chỉ có 1 alternative là người dùng.
    # - `criteria_weights`: Trọng số cho mỗi kỹ năng (có thể là điểm yêu cầu của công việc)
    # - `impacts`: Loại tác động (1 cho lợi ích, -1 cho chi phí). Ở đây tất cả là lợi ích.
    
    # Chuyển đổi dữ liệu user_answers và job_required_skills thành định dạng phù hợp
    # cho hàm topsis_score của bạn.
    
    # Ví dụ: nếu topsis_score mong đợi một mảng 2D cho alternatives
    # và các mảng riêng cho trọng số và tác động.
    
    # Lấy danh sách các kỹ năng chung (có trong cả user_answers và job_required_skills)
    common_skills = list(set(user_answers.keys()) & set(job_required_skills.keys()))
    
    if not common_skills:
        raise HTTPException(status_code=400, detail="No common skills found between user answers and job requirements.")

    # Tạo ma trận quyết định và các tham số cho TOPSIS
    user_skill_scores = [user_answers[skill] for skill in common_skills]
    job_skill_weights = [job_required_skills[skill] for skill in common_skills] # Có thể dùng điểm yêu cầu làm trọng số
    
    # Giả sử tất cả các kỹ năng đều là tiêu chí "lợi ích" (càng cao càng tốt)
    impacts = [1] * len(common_skills) 
    
    # Chuyển đổi sang định dạng ma trận cho TOPSIS (nếu cần)
    decision_matrix = [user_skill_scores]
    
    # Gọi hàm TOPSIS của bạn
    # topsis_score cần được điều chỉnh để trả về định dạng phù hợp
    # Ví dụ: topsis_score(decision_matrix, job_skill_weights, impacts) -> trả về điểm tổng
    # Để có "recommend_top" các kỹ năng riêng lẻ, chúng ta cần một logic khác
    
    # Tính toán điểm phù hợp của từng kỹ năng và sự chênh lệch
    skill_suitability_scores = {}
    skill_gaps = [] # Lưu trữ các kỹ năng cần cải thiện
    
    overall_suitability_score = 0
    total_skill_weight = 0
    
    for skill in common_skills:
        user_score = user_answers[skill]
        required_score = job_required_skills.get(skill, 3) # Mặc định 3 nếu không có trong job data
        
        # Tính toán điểm phù hợp cho từng kỹ năng
        # Có thể dùng tỷ lệ hoặc chênh lệch
        suitability = (user_score / required_score) * 5 if required_score > 0 else 0 # Điểm phù hợp tương đối
        skill_suitability_scores[skill] = suitability
        
        # Tính điểm tổng thể có trọng số (giả sử job_required_skills là trọng số)
        overall_suitability_score += user_score * required_score
        total_skill_weight += required_score

        # Nếu điểm người dùng thấp hơn điểm yêu cầu, thêm vào danh sách cần cải thiện
        if user_score < required_score:
            gap = required_score - user_score
            skill_gaps.append({"skill": skill, "gap": gap, "user_score": user_score, "required_score": required_score})
            
    # Sắp xếp các kỹ năng cần cải thiện theo độ lớn của khoảng cách, giảm dần
    skill_gaps.sort(key=lambda x: x["gap"], reverse=True)
    
    # Lấy 3 kỹ năng hàng đầu cần cải thiện
    recommend_top_skills_to_develop = []
    # Chỉ lấy các kỹ năng có điểm chênh lệch > 0
    filtered_gaps = [s for s in skill_gaps if s["gap"] > 0]
    for i, item in enumerate(filtered_gaps[:3]): # Lấy top 3
        recommend_top_skills_to_develop.append(
            [f"{item['skill'].replace('_', ' ').title()} (Bạn: {item['user_score']}/5, Yêu cầu: {item['required_score']}/5)", item['gap']]
        )

    # Tính điểm phù hợp tổng thể (có thể là điểm TOPSIS hoặc điểm trung bình trọng số)
    if total_skill_weight > 0:
        overall_average_score = overall_suitability_score / total_skill_weight
    else:
        overall_average_score = 0

    # Tạo văn bản tóm tắt
    summary_text = f"Chào {full_name}, dựa trên đánh giá của bạn và yêu cầu của vị trí {job_position}:"
    if overall_average_score >= 4.0:
        summary_text += "Bạn có mức độ phù hợp rất cao với vị trí này. Tiếp tục phát huy các thế mạnh của mình!"
    elif overall_average_score >= 3.0:
        summary_text += "Bạn có mức độ phù hợp khá tốt. Một số kỹ năng cần được trau dồi thêm để đạt đến mức xuất sắc."
    else:
        summary_text += "Bạn có những kỹ năng cơ bản tốt. Để phù hợp hơn với vị trí này, bạn nên tập trung cải thiện các kỹ năng được đề xuất."

    # Lấy các gợi ý từ job_data
    recommend_company = job_data.get("recommended_companies", [])
    recommend_learning_path = job_data.get("learning_paths", [])

    return {
        "full_name": full_name,
        "job_position": job_position,
        "summary_text": summary_text,
        "recommend_top": recommend_top_skills_to_develop, # Kỹ năng nên phát triển
        "recommend_company": recommend_company,
        "recommend_learning_path": recommend_learning_path,
        "overall_suitability_score": round(overall_average_score, 2) # Có thể dùng điểm TOPSIS thực tế nếu có
    }