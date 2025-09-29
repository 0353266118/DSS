const API = "http://127.0.0.1:8000/api";

// Hàm tải danh sách các vị trí ứng tuyển (PHIÊN BẢN CẬP NHẬT)
async function loadJobs() {
    try {
        let res = await fetch(`${API}/jobs`);
        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
        let jobs = await res.json();
        let select = document.getElementById("jobSelect");
        
        let defaultOpt = document.createElement("option");
        defaultOpt.value = "";
        defaultOpt.innerText = "Chọn vị trí mong muốn";
        defaultOpt.disabled = true;
        defaultOpt.selected = true;
        select.appendChild(defaultOpt);

        jobs.forEach(j => {
            let opt = document.createElement("option");
            // Giá trị gửi đi vẫn là tên tiếng Anh để khớp với logic backend
            opt.value = j.position; 
            // Nội dung hiển thị cho người dùng sẽ là tiếng Việt
            opt.innerText = `${j.position_vi} (${j.position})`; 
            select.appendChild(opt);
        });
    } catch (error) {
        console.error("Lỗi khi tải danh sách vị trí:", error);
    }
}

// Hàm tải và hiển thị các câu hỏi (Không thay đổi)
async function loadQuestions() {
    try {
        let res = await fetch(`${API}/questions`);
        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
        let data = await res.json();
        let questionsDiv = document.getElementById("questions");
        questionsDiv.innerHTML = '';

        let questionCounter = 1;
        data.forEach(skill => {
            skill.questions.forEach((q, qIdx) => {
                let questionGroup = document.createElement("div");
                questionGroup.classList.add("question-group");
                questionGroup.setAttribute('data-skill-name', skill.skill); 
                let questionText = document.createElement("p");
                questionText.classList.add("question-text");
                questionText.innerText = `${questionCounter}. ${q}`; 
                questionGroup.appendChild(questionText);
                questionCounter++;
                let ratingOptions = document.createElement("div");
                ratingOptions.classList.add("rating-options");
                for (let i = 1; i <= 5; i++) {
                    let input = document.createElement("input");
                    input.type = "radio";
                    input.id = `q-${skill.skill}-${qIdx}-r${i}`;
                    input.name = `skill-${skill.skill}-q${qIdx}`;
                    input.value = i;
                    if (i === 3) input.checked = true;
                    ratingOptions.appendChild(input);
                    let label = document.createElement("label");
                    label.htmlFor = `q-${skill.skill}-${qIdx}-r${i}`;
                    label.innerText = i;
                    ratingOptions.appendChild(label);
                }
                questionGroup.appendChild(ratingOptions);
                questionsDiv.appendChild(questionGroup); 
            });
        });
    } catch (error) {
        console.error("Lỗi khi tải câu hỏi:", error);
    }
}

// Hàm cập nhật giá trị hiển thị của thanh trượt (Không thay đổi)
function updateWeightValue(id, value) {
    document.getElementById(id + 'Value').innerText = value;
}

// Hàm gửi khảo sát (Không thay đổi)
async function submitSurvey() {
    const fullName = document.getElementById("fullName").value;
    const university = document.getElementById("university").value;
    const job = document.getElementById("jobSelect").value;

    if (!fullName || !university || !job) {
        alert("Vui lòng điền đầy đủ thông tin cá nhân và chọn vị trí ứng tuyển.");
        return;
    }
    const user_scores = {};
    const skillNames = [...new Set(Array.from(document.querySelectorAll('.question-group')).map(q => q.getAttribute('data-skill-name')))];
    skillNames.forEach(skillName => {
        let skillAnswers = [];
        document.querySelectorAll(`.question-group[data-skill-name="${skillName}"]`).forEach(qGroup => {
            const selectedRadio = qGroup.querySelector('input[type="radio"]:checked');
            if (selectedRadio) {
                skillAnswers.push(parseInt(selectedRadio.value));
            }
        });
        if (skillAnswers.length > 0) {
            user_scores[skillName] = skillAnswers.reduce((a, b) => a + b, 0) / skillAnswers.length;
        }
    });
    const weights = {
        relevance: parseFloat(document.getElementById("weightRelevance").value),
        demand: parseFloat(document.getElementById("weightDemand").value),
        effort: parseFloat(document.getElementById("weightEffort").value),
        adaptability: parseFloat(document.getElementById("weightAdaptability").value),
        growth: parseFloat(document.getElementById("weightGrowth").value)
    };
    const payload = { job, weights, user_scores, fullName, university };
    const submitButton = document.querySelector('.btn-submit');
    submitButton.innerText = 'Đang phân tích...';
    submitButton.disabled = true;
    try {
        const res = await fetch(`${API}/compute`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        if (!res.ok) {
            const errorData = await res.json();
            throw new Error(errorData.detail || `HTTP error! status: ${res.status}`);
        }
        const result = await res.json();
        displayResults(result);
    } catch (error) {
        console.error("Lỗi khi gửi yêu cầu tính toán:", error);
        alert(`Đã xảy ra lỗi: ${error.message}`);
    } finally {
        submitButton.innerText = 'Xem Kết Quả Xếp Hạng';
        submitButton.disabled = false;
    }
}

// --- HÀM HIỂN THỊ KẾT QUẢ ĐÃ SỬA LỖI [OBJECT OBJECT] ---
function displayResults(result) {
    const resultsSection = document.getElementById("results-section");
    document.getElementById("summaryText").innerText = result.summary_text || "Đã có kết quả phân tích.";
    
    // Hiển thị Top Kỹ năng
    const recommendedSkillsUl = document.getElementById("recommendedSkills");
    recommendedSkillsUl.innerHTML = "";
    if (result.recommend_top && result.recommend_top.length > 0) {
        result.recommend_top.forEach((r, index) => {
            let li = document.createElement("li");
            let rankBadge = `<span class="rank-badge">#${index + 1}</span>`;
            if (index === 0) rankBadge = '<span class="rank-badge gold"><i class="fas fa-trophy"></i> #1</span>';
            else if (index === 1) rankBadge = '<span class="rank-badge silver"><i class="fas fa-medal"></i> #2</span>';
            else if (index === 2) rankBadge = '<span class="rank-badge bronze"><i class="fas fa-award"></i> #3</span>';
            li.innerHTML = `${rankBadge} <strong>${r.skill}</strong> (Điểm TOPSIS: ${r.score})`;
            recommendedSkillsUl.appendChild(li);
        });
    }
    
    // SỬA LỖI Ở ĐÂY: Hiển thị chi tiết thông tin công ty
    // SỬA LỖI Ở ĐÂY: Hiển thị chi tiết thông tin công ty
    const suitableCompaniesUl = document.getElementById("suitableCompanies");
    suitableCompaniesUl.innerHTML = "";
    if (result.recommend_company && result.recommend_company.length > 0) {
        result.recommend_company.forEach(company => {
            let li = document.createElement("li");
            li.innerHTML = `
                <div class="company-info">
                    <div class="company-name"><i class="fas fa-building"></i> <strong>${company.name}</strong></div>
                    <div class="company-job-title">Vị trí ví dụ: <em>${company.job_title_example}</em></div>
                    
                    <!-- THAY ĐỔI DÒNG NÀY -->
                    <div class="company-skills">Kỹ năng mềm yêu cầu: <span>${company.required_skills_example.join(', ')}</span></div>

                </div>
            `;
            suitableCompaniesUl.appendChild(li);
        });
    }

    // Hiển thị Lộ trình học
    const learningPathsUl = document.getElementById("learningPaths");
    learningPathsUl.innerHTML = "";
    if (result.recommend_learning_path && result.recommend_learning_path.length > 0) {
        result.recommend_learning_path.forEach(path => {
            let li = document.createElement("li");
            li.innerHTML = `<i class="fas fa-graduation-cap"></i> ${path}`;
            learningPathsUl.appendChild(li);
        });
    }
    
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// Gọi các hàm tải dữ liệu khi trang đã tải xong (Không thay đổi)
document.addEventListener("DOMContentLoaded", () => {
    loadJobs();
    loadQuestions();
});

// Thêm sự kiện cho nút "Bắt đầu ngay!" (Không thay đổi)
document.querySelector('.hero-section .btn-primary').addEventListener('click', (e) => {
    e.preventDefault();
    document.getElementById('survey-section').scrollIntoView({ behavior: 'smooth' });
});