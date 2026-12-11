import random

POTION_SLOTS = 10
INGREDIENT_SLOTS = 25
POTION_STACK_LIMIT = 10
INGREDIENT_STACK_LIMIT = 25
DAILY_INGREDIENT_REWARD = 5

INGREDIENT_POOL = [f"Інгредієнт_{i}" for i in range(1, 201)]
POTION_POOL = {
    f"Зілля_{i}": {
        "recipe": {f"Інгредієнт_{i}": 2, f"Інгредієнт_{(i % 200) + 1}": 1},
        "price": 50 + (i * 2)
    } for i in range(1, 51)
}

WIN_GOLD = 1000
MAX_DAYS = 20
START_GOLD = 100



def create_inventory(max_slots, stack_limit, name):
    return {
        "max_slots": max_slots,
        "stack_limit": stack_limit,
        "name": name,
        "slots": {}
    }


def get_used_slots(inventory):
    stack_limit = inventory["stack_limit"]
    return sum((qty + stack_limit - 1) // stack_limit for qty in inventory["slots"].values())


def add_item(inventory, item_name, amount=1):
    if amount <= 0:
        return

    stack_limit = inventory["stack_limit"]
    slots = inventory["slots"]
    current_slots_used = get_used_slots(inventory)
    temp_amount = amount

    if item_name in slots:
        current_qty = slots[item_name]
        space_in_existing = (stack_limit - (current_qty % stack_limit)) % stack_limit
        if temp_amount <= space_in_existing:
            slots[item_name] += temp_amount
            return
        temp_amount -= space_in_existing

    needed_slots = (temp_amount + stack_limit - 1) // stack_limit
    if current_slots_used + needed_slots > inventory["max_slots"]:
        raise RuntimeError(f"Інвентар '{inventory['name']}' переповнений! Не вистачає місця.")

    slots[item_name] = slots.get(item_name, 0) + amount


def remove_item(inventory, item_name, amount=1):
    slots = inventory["slots"]
    if item_name not in slots or slots[item_name] < amount:
        raise ValueError(f"Недостатньо предмета '{item_name}' у '{inventory['name']}'.")

    slots[item_name] -= amount
    if slots[item_name] == 0:
        del slots[item_name]


def show_inventory(inventory):
    used = get_used_slots(inventory)
    print(f"\n--- {inventory['name']} (Слотів: {used}/{inventory['max_slots']}) ---")
    if not inventory["slots"]:
        print("  [Порожньо]")
    else:
        for item, qty in inventory["slots"].items():
            print(f"  • {item}: {qty} шт.")



def gather_ingredients(ing_inv):
    print(f"\nВи вирушили на пошуки інгредієнтів...")
    for _ in range(DAILY_INGREDIENT_REWARD):
        found_item = random.choice(INGREDIENT_POOL)
        try:
            add_item(ing_inv, found_item, 1)
            print(f"  + Знайдено: {found_item}")
        except RuntimeError as e:
            print(f"  ! {e} ({found_item} довелося викинути)")
            break


def craft_potion(ing_inv, pot_inv, potion_name):
    if potion_name not in POTION_POOL:
        raise ValueError(f"Невідомий рецепт: '{potion_name}'.")

    recipe = POTION_POOL[potion_name]["recipe"]

    for req_item, req_qty in recipe.items():
        if ing_inv["slots"].get(req_item, 0) < req_qty:
            raise ValueError(f"Бракує інгредієнтів! Потрібно {req_item}: {req_qty} шт.")

    add_item(pot_inv, potion_name, 1)

    for req_item, req_qty in recipe.items():
        remove_item(ing_inv, req_item, req_qty)

    print(f"\n[Успіх] Зварено {potion_name}!")


def sell_potion(pot_inv, potion_name, amount=1):

    if potion_name not in POTION_POOL:
        raise ValueError(f"Зілля '{potion_name}' не існує.")

    remove_item(pot_inv, potion_name, amount)
    earned = POTION_POOL[potion_name]["price"] * amount
    print(f"\n[Продаж] Продано {potion_name} ({amount} шт.) за {earned} золота!")
    return earned


def show_available_recipes(ing_inv):
    print("\n--- Доступні для крафту зілля (з ваших інгредієнтів) ---")
    can_craft_any = False
    for p_name, data in POTION_POOL.items():
        recipe = data["recipe"]
        if all(ing_inv["slots"].get(ing, 0) >= qty for ing, qty in recipe.items()):
            print(f"  * {p_name} (Ціна: {data['price']} золота) -> Рецепт: {recipe}")
            can_craft_any = True

    if not can_craft_any:
        print("  Зараз немає інгредієнтів на жодне зілля. Ось приклади рецептів:")
        for p_name in list(POTION_POOL.keys())[:5]:
            print(f"  - {p_name} (Ціна: {POTION_POOL[p_name]['price']}) -> {POTION_POOL[p_name]['recipe']}")


def main():
    gold = START_GOLD
    day = 1
    ingredient_inv = create_inventory(INGREDIENT_SLOTS, INGREDIENT_STACK_LIMIT, "Сумка інгредієнтів")
    potion_inv = create_inventory(POTION_SLOTS, POTION_STACK_LIMIT, "Полиця зілля")

    print("=== СИМУЛЯТОР АЛХІМІКА ===")
    print(f"Мета: зібрати {WIN_GOLD} золота за {MAX_DAYS} днів.")

    gather_ingredients(ingredient_inv)

    while day <= MAX_DAYS:
        if gold >= WIN_GOLD:
            print(f"\n ПЕРЕМОГА! Ви зібрали {gold} золота на {day}-й день!")
            return

        print(f"\n=========================================")
        print(f"День: {day}/{MAX_DAYS} | Золото: {gold}/{WIN_GOLD}")
        print("Дії: [1] Інвентар  [2] Рецепти  [3] Зварити зілля  [4] Продати зілля  [5] Наступний день  [0] Вихід")

        choice = input("Ваш вибір: ").strip()

        try:
            if choice == "1":
                show_inventory(ingredient_inv)
                show_inventory(potion_inv)

            elif choice == "2":
                show_available_recipes(ingredient_inv)

            elif choice == "3":
                p_name = input("Введіть назву зілля (напр. Зілля_1): ").strip()
                craft_potion(ingredient_inv, potion_inv, p_name)

            elif choice == "4":
                p_name = input("Введіть назву зілля для продажу: ").strip()
                qty = int(input("Кількість: ").strip())
                if qty <= 0:
                    raise ValueError("Кількість має бути більшою за 0.")
                gold += sell_potion(potion_inv, p_name, qty)

            elif choice == "5":
                day += 1
                if day <= MAX_DAYS:
                    gather_ingredients(ingredient_inv)

            elif choice == "0":
                print("Гру завершено.")
                return

            else:
                print("Невідома команда. Спробуйте ще раз.")

        except (ValueError, RuntimeError) as e:
            print(f"\n[Помилка] {e}")

    print(f"\n ПОРАЗКА! Час вийшов. Ви зібрали лише {gold} з {WIN_GOLD} золота.")


if __name__ == "__main__":
    main()
