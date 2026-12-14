"""Модуль маршрутизации и декодирования телеметрических кадров Modbus RTU."""


def parse_frame(frame_list):
    """Извлекает из бинарного кадра Modbus адрес устройства, код функции и полезные данные."""
    if len(frame_list) < 4:
        raise ValueError("Некорректная длина кадра Modbus RTU.")
    slave_id = frame_list[0]
    func_code = frame_list[1]
    data_bytes = frame_list[2:-2]
    return slave_id, func_code, data_bytes


def filter_known_slaves(slave_id, allowed_set):
    """Проверяет, входит ли адрес ведомого устройства в множество разрешенных адресов."""
    return slave_id in allowed_set


def format_telemetry_dict(device_id, reg_dict):
    """Формирует сводный словарь состояния регистров опрошенного устройства."""
    return {
        "device_id": device_id,
        "registers_count": len(reg_dict),
        "registers": dict(reg_dict),
    }


if __name__ == "__main__":
    # Блок автономного тестирования функций модуля
    test_frame = [5, 3, 0, 100, 0, 2, 180, 22]
    test_allowed = {1, 3, 5, 12}

    dev_id, f_code, payload = parse_frame(test_frame)
    is_valid = filter_known_slaves(dev_id, test_allowed)
    summary = format_telemetry_dict(dev_id, {"40001": 100, "40002": 2})

    print(f"[Автотест модуля] Разобранный кадр: ID={dev_id}, FC={f_code}, Data={payload}")
    print(f"[Автотест модуля] Авторизация в сети: {is_valid}")
    print(f"[Автотест модуля] Сводка телеметрии: {summary}")
