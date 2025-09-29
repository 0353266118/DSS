# topsis.py
import numpy as np

def topsis_score(decision_matrix, weights, impacts):
    """
    Thực hiện thuật toán TOPSIS để xếp hạng các phương án.

    Args:
        decision_matrix (np.ndarray): Ma trận quyết định (m hàng x n cột), 
                                     m là số phương án (kỹ năng), n là số tiêu chí.
        weights (np.ndarray): Mảng 1D chứa trọng số của các tiêu chí.
        impacts (np.ndarray): Mảng 1D chứa tác động của tiêu chí (1 cho Benefit, -1 cho Cost).

    Returns:
        np.ndarray: Một mảng chứa điểm số cuối cùng cho mỗi phương án (kỹ năng).
    """
    # Chuyển đổi sang numpy array để dễ tính toán
    matrix = np.array(decision_matrix, dtype=float)
    weights = np.array(weights, dtype=float)
    impacts = np.array(impacts, dtype=float)

    # Bước 1: Chuẩn hóa ma trận quyết định (Vector Normalization)
    norm_matrix = matrix / np.sqrt(np.sum(matrix**2, axis=0))

    # Bước 2: Xây dựng ma trận quyết định có trọng số
    weighted_matrix = norm_matrix * weights

    # Bước 3: Xác định giải pháp lý tưởng tốt nhất (PIS) và tồi nhất (NIS)
    # PIS là giá trị tốt nhất ở mỗi cột, NIS là giá trị tệ nhất ở mỗi cột
    pis = np.zeros(matrix.shape[1])
    nis = np.zeros(matrix.shape[1])

    for j in range(matrix.shape[1]):
        if impacts[j] == 1:  # Tiêu chí Benefit (càng lớn càng tốt)
            pis[j] = np.max(weighted_matrix[:, j])
            nis[j] = np.min(weighted_matrix[:, j])
        else:  # Tiêu chí Cost (càng nhỏ càng tốt)
            pis[j] = np.min(weighted_matrix[:, j])
            nis[j] = np.max(weighted_matrix[:, j])

    # Bước 4: Tính khoảng cách Euclidean từ mỗi phương án đến PIS và NIS
    dist_to_pis = np.sqrt(np.sum((weighted_matrix - pis)**2, axis=1))
    dist_to_nis = np.sqrt(np.sum((weighted_matrix - nis)**2, axis=1))

    # Bước 5: Tính toán độ gần tương đối với giải pháp lý tưởng
    # Thêm một số rất nhỏ vào mẫu số để tránh chia cho 0
    closeness = dist_to_nis / (dist_to_pis + dist_to_nis + 1e-8)

    return closeness