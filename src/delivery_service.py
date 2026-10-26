import datetime


def calculate_delivery_cost(weight: float, distance: int, package_type: str, is_express: bool = False) -> tuple:
    if weight < 0.1 or weight > 50.0 or distance < 1 or distance > 5000:
        return -1, "0000-00-00"

    valid_types = ["обычный", "хрупкий", "опасный"]
    if package_type not in valid_types:
        return -1, "0000-00-00"

    base_cost = 200
    distance_cost = distance * 5
    total_cost = base_cost + distance_cost

    # > на >= (вес 5.0 кг не учитывался)
    if weight >= 5.0 and weight < 20.0:
        total_cost *= 1.2
    elif weight >= 20.0:
        total_cost *= 1.5

    if package_type == "хрупкий":
        total_cost += 300
    elif package_type == "опасный":
        total_cost += 1000

    # 0.5 на 1.5
    if is_express:
        total_cost *= 1.5

    current_date = datetime.date(2026, 9, 3)
    days_needed = max(1, distance // 500)

    # добавлен max(1, ...) (баг: доставка за 0 дней)
    if is_express:
        days_needed = max(1, days_needed // 2)

    delivery_date = current_date + datetime.timedelta(days=days_needed)
    return int(total_cost), delivery_date.strftime("%Y-%m-%d")