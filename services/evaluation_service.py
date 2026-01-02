def calculate_weighted_score(student_avg, teacher_score, student_weight, teacher_weight):
    """
    Fonksiyonel programlama prensibi: Saf fonksiyon
    Girdi alır, çıktı üretir, yan etki yok
    """
    return (student_avg * student_weight) + (teacher_score * teacher_weight)


def calculate_final_score(student_avg, teacher_score, config):
    """
    Config objesi kullanarak final not hesaplama
    OOP + Fonksiyonel programlama birlikte
    """
    return calculate_weighted_score(
        student_avg, 
        teacher_score, 
        config.student_weight, 
        config.teacher_weight
    )