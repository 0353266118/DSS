const API = "http://127.0.0.1:8000/api";

// Hàm tải danh sách các vị trí ứng tuyển
async function loadJobs() {
  try {
    let res = await fetch(`${API}/jobs`);
    if (!res.ok) {
      throw new Error(`HTTP error! status: ${res.status}`);
    }
    let jobs = await res.json();
    let select = document.getElementById("jobSelect");
    
    // Thêm option mặc định
    let defaultOpt = document.createElement("option");
    defaultOpt.value = "";
    defaultOpt.innerText = "Chọn vị trí mong muốn";
    defaultOpt.disabled = true;
    defaultOpt.selected = true;
    select.appendChild(defaultOpt);

    jobs.forEach(j => {
      let opt = document.createElement("option");
      opt.value = j.position;
      opt.innerText = j.position;
      select.appendChild(opt);
    });
  } catch (error) {
    console.error("Lỗi khi tải danh sách vị trí:", error);
    // Hiển thị thông báo lỗi cho người dùng nếu cần
  }
}

// Hàm tải và hiển thị các câu hỏi đánh giá kỹ năng
async function loadQuestions() {
  try {
    let res = await fetch(`${API}/questions`);
    if (!res.ok) {
      throw new Error(`HTTP error! status: ${res.status}`);
    }
    let data = await res.json();
    let questionsDiv = document.getElementById("questions");
    questionsDiv.innerHTML = ''; // Xóa nội dung cũ nếu có

    data.forEach(skill => {
      let skillGroupDiv = document.createElement("div");
      skillGroupDiv.classList.add("skill-group"); // Thêm class cho nhóm kỹ năng
      
      let skillTitle = document.createElement("p");
      skillTitle.classList.add("skill-title");
      skillTitle.innerHTML = `<i class="fas fa-cogs"></i> Kỹ năng: <strong>${skill.skill.replace(/_/g, ' ').toUpperCase()}</strong>`; // Tên kỹ năng đẹp hơn
      skillGroupDiv.appendChild(skillTitle);

      skill.questions.forEach((q, qIdx) => {
        let questionGroup = document.createElement("div");
        questionGroup.classList.add("question-group");

        let questionText = document.createElement("p");
        questionText.classList.add("question-text");
        questionText.innerText = q;
        questionGroup.appendChild(questionText);

        let ratingOptions = document.createElement("div");
        ratingOptions.classList.add("rating-options");

        for (let i = 1; i <= 5; i++) {
          let input = document.createElement("input");
          input.type = "radio";
          input.id = `q-${skill.skill}-${qIdx}-r${i}`;
          input.name = `skill-${skill.skill}-q${qIdx}`; // Đặt tên duy nhất cho mỗi câu hỏi
          input.value = i;
          if (i === 3) { // Mặc định chọn 3
            input.checked = true;
          }
          ratingOptions.appendChild(input);

          let label = document.createElement("label");
          label.htmlFor = `q-${skill.skill}-${qIdx}-r${i}`;
          label.innerText = i;
          ratingOptions.appendChild(label);
        }
        questionGroup.appendChild(ratingOptions);
        skillGroupDiv.appendChild(questionGroup);
      });
      questionsDiv.appendChild(skillGroupDiv);
    });
  } catch (error) {
    console.error("Lỗi khi tải câu hỏi:", error);
    // Hiển thị thông báo lỗi cho người dùng nếu cần
  }
}

// Hàm gửi khảo sát và hiển thị kết quả
async function submitSurvey() {
  // Lấy thông tin cá nhân
  let fullName = document.getElementById("fullName").value;
  let university = document.getElementById("university").value;
  let job = document.getElementById("jobSelect").value;

  // Kiểm tra các trường bắt buộc
  if (!fullName || !university || !job) {
    alert("Vui lòng điền đầy đủ thông tin cá nhân và chọn vị trí ứng tuyển.");
    return;
  }
  
  const allRadioGroups = document.querySelectorAll('.question-group');
  let allAnswered = true;
  allRadioGroups.forEach(group => {
    const radios = group.querySelectorAll('input[type="radio"]');
    let groupAnswered = false;
    radios.forEach(radio => {
      if (radio.checked) {
        groupAnswered = true;
      }
    });
    if (!groupAnswered) {
      allAnswered = false;
      // Có thể thêm class lỗi hoặc highlight câu hỏi chưa trả lời
      group.style.border = '1px solid red'; // Ví dụ đơn giản
    } else {
       group.style.border = 'none';
    }
  });

  if (!allAnswered) {
    alert("Vui lòng trả lời tất cả các câu hỏi đánh giá kỹ năng.");
    return;
  }


  let answers = {};
  // Lấy tất cả các nhóm câu hỏi (radio button)
  document.querySelectorAll('.skill-group').forEach(skillGroupDiv => {
      const skillTitleElement = skillGroupDiv.querySelector('.skill-title strong');
      // Trích xuất tên kỹ năng từ text, ví dụ "Kỹ năng: COMMUNICATION" -> "COMMUNICATION"
      const skillNameRaw = skillTitleElement.innerText.trim();
      const skillName = skillNameRaw.split(': ')[1].toLowerCase(); // Lấy phần sau dấu ":" và chuyển về chữ thường

      let skillAnswers = [];
      skillGroupDiv.querySelectorAll('.question-group').forEach(questionGroup => {
          const selectedRadio = questionGroup.querySelector('input[type="radio"]:checked');
          if (selectedRadio) {
              skillAnswers.push(parseInt(selectedRadio.value));
          }
      });
      
      if (skillAnswers.length > 0) {
          answers[skillName] = skillAnswers.reduce((a, b) => a + b, 0) / skillAnswers.length;
      }
  });


  try {
    let res = await fetch(`${API}/compute`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        fullName,
        university,
        job,
        answers // answers đã là object với giá trị trung bình cho mỗi skill
      })
    });

    if (!res.ok) {
      throw new Error(`HTTP error! status: ${res.status}`);
    }

    let result = await res.json();
    console.log("Kết quả từ API:", result);

    // Cập nhật phần tổng quan
    document.getElementById("summaryText").innerText = result.summary_text || "Bạn đã hoàn thành khảo sát.";

    // Cập nhật biểu đồ kỹ năng (placeholder)
    const skillChartDiv = document.getElementById("skillChart");
    skillChartDiv.innerHTML = ''; // Xóa biểu đồ cũ nếu có
    // TODO: Tích hợp thư viện biểu đồ như Chart.js ở đây để vẽ biểu đồ từ 'answers' hoặc dữ liệu tương tự
    // Ví dụ đơn giản:
    let chartPlaceholder = document.createElement('p');
    chartPlaceholder.innerText = 'Biểu đồ kỹ năng của bạn sẽ hiển thị ở đây (chức năng đang phát triển).';
    skillChartDiv.appendChild(chartPlaceholder);
    

    // Cập nhật kỹ năng mềm nên phát triển
    let recommendedSkillsUl = document.getElementById("recommendedSkills");
    recommendedSkillsUl.innerHTML = "";
    if (result.recommend_top && result.recommend_top.length > 0) {
      result.recommend_top.forEach(r => {
        let li = document.createElement("li");
        li.innerHTML = `<i class="fas fa-check-circle"></i> ${r[0]} (Điểm phù hợp: ${r[1].toFixed(2)})`; // Định dạng điểm số
        recommendedSkillsUl.appendChild(li);
      });
    } else {
      recommendedSkillsUl.innerHTML = '<li>Không có gợi ý kỹ năng cụ thể nào vào lúc này.</li>';
    }

    // Cập nhật các công ty phù hợp
    let suitableCompaniesUl = document.getElementById("suitableCompanies");
    suitableCompaniesUl.innerHTML = "";
    if (result.recommend_company && result.recommend_company.length > 0) {
      result.recommend_company.forEach(company => {
        let li = document.createElement("li");
        li.innerHTML = `<i class="fas fa-building"></i> ${company}`;
        suitableCompaniesUl.appendChild(li);
      });
    } else {
      suitableCompaniesUl.innerHTML = '<li>Không có gợi ý công ty phù hợp nào vào lúc này.</li>';
    }

    // Cập nhật lộ trình học tập gợi ý
    let learningPathsUl = document.getElementById("learningPaths");
    learningPathsUl.innerHTML = "";
    if (result.recommend_learning_path && result.recommend_learning_path.length > 0) {
      result.recommend_learning_path.forEach(path => {
        let li = document.createElement("li");
        li.innerHTML = `<i class="fas fa-graduation-cap"></i> ${path}`;
        learningPathsUl.appendChild(li);
      });
    } else {
      learningPathsUl.innerHTML = '<li>Không có gợi ý lộ trình học tập nào vào lúc này.</li>';
    }

    // Cuộn đến phần kết quả
    document.getElementById("results-section").scrollIntoView({ behavior: 'smooth' });

  } catch (error) {
    console.error("Lỗi khi gửi khảo sát hoặc nhận kết quả:", error);
    alert("Đã xảy ra lỗi trong quá trình xử lý khảo sát. Vui lòng thử lại sau.");
  }
}

// Gọi các hàm khi DOM đã tải xong
document.addEventListener("DOMContentLoaded", () => {
  loadJobs();
  loadQuestions();
});

// Thêm sự kiện cho nút "Bắt đầu khảo sát ngay!"
document.querySelector('.hero-section .btn-primary').addEventListener('click', (e) => {
  e.preventDefault();
  document.getElementById('survey-section').scrollIntoView({ behavior: 'smooth' });
});

// Bạn có thể thêm các hàm xử lý cho nút "Chia sẻ" và "Làm lại khảo sát" nếu cần
// Ví dụ:
// document.querySelector('.cta-share .btn-secondary:nth-child(1)').addEventListener('click', () => {
//   alert('Chức năng chia sẻ đang được phát triển!');
// });

// document.querySelector('.cta-share .btn-secondary:nth-child(2)').addEventListener('click', () => {
//   location.reload(); // Tải lại trang để làm lại khảo sát
// });