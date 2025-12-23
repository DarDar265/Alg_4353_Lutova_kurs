from expression_tree import ExpressionTree


def main():
    print("Дерево выражений - Демонстрация работы")
    print()

    test_expressions = [
        "2 + 3 * 4",
        "(2 + 3) * 4",
        "2 ^ 3 ^ 2",
        "-5 + 3",
        "10 / 2 - 3",
        "(1 + 2) * (3 - 4)",
        "2 * -3",
        "-(-5)",
    ]

    for expr in test_expressions:
        try:
            print(f"\n{'=' * 60}")
            print(f"Выражение: {expr}")
            print('-' * 60)

            tree = ExpressionTree(expr)

            result = tree.evaluate()
            print(f"Результат: {result}")

            print(f"\nИнфиксная форма:  {tree.to_infix()}")
            print(f"Префиксная форма: {tree.to_prefix()}")
            print(f"Постфиксная форма: {tree.to_postfix()}")

            print(f"\nВизуализация дерева:")
            print(tree.visualize())

        except ValueError as e:
            print(f"Ошибка валидации: {e}")
        except ZeroDivisionError as e:
            print(f"Ошибка вычисления: {e}")
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")

    print("\n" + "=" * 60)
    print("Интерактивный режим")
    print("Введите 'exit' для выхода")
    print("=" * 60)

    while True:
        try:
            user_input = input("\nВведите выражение: ").strip()

            if user_input.lower() in ['exit', 'quit', 'выход']:
                print("До свидания!")
                break

            if not user_input:
                continue

            tree = ExpressionTree(user_input)

            result = tree.evaluate()
            print(f"Результат: {result}")

            print(f"\nИнфиксная форма:  {tree.to_infix()}")
            print(f"Префиксная форма: {tree.to_prefix()}")
            print(f"Постфиксная форма: {tree.to_postfix()}")

            print(f"\nВизуализация дерева:")
            print(tree.visualize())

        except ValueError as e:
            print(f"Ошибка валидации: {e}")
        except ZeroDivisionError as e:
            print(f"Ошибка вычисления: {e}")
        except KeyboardInterrupt:
            print("\n\nПрервано пользователем. До свидания!")
            break
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")


if __name__ == "__main__":
    main()

