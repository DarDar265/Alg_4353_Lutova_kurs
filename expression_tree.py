class Node:
    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right

    def is_operator(self):
        return self.value in ['+', '-', '*', '/', '^']

    def is_number(self):
        return isinstance(self.value, (int, float))


class ExpressionTree:

    # Приоритеты операций
    PRECEDENCE = {
        '+': 1,
        '-': 1,
        '*': 2,
        '/': 2,
        '^': 3,
        'u-': 4
    }

    def __init__(self, expression):
        self.expression = expression.strip()
        self.root = None
        self._validate_expression()
        self.root = self._build_tree(self.expression)

    def _validate_expression(self):
        if not self.expression:
            raise ValueError("Выражение не может быть пустым")

        # Проверка на незакрытые скобки
        bracket_count = 0
        for char in self.expression:
            if char == '(':
                bracket_count += 1
            elif char == ')':
                bracket_count -= 1
                if bracket_count < 0:
                    raise ValueError("Несоответствие скобок: лишняя закрывающая скобка")

        if bracket_count > 0:
            raise ValueError("Несоответствие скобок: незакрытые скобки")

        # Проверка на допустимые символы
        allowed_chars = set('0123456789+-*/^() \t')
        for char in self.expression:
            if char not in allowed_chars:
                raise ValueError(f"Недопустимый символ: '{char}'")

        # Проверка на пустые скобки
        if '()' in self.expression:
            raise ValueError("Пустые скобки недопустимы")

    def _get_tokens(self, expr):
        tokens = []
        i = 0
        while i < len(expr):
            if expr[i].isspace():
                i += 1
                continue

            if expr[i] in '()+-*/^':
                if expr[i] == '-' and (not tokens or tokens[-1] in ('+', '-', '*', '/', '^', '(')):
                    tokens.append('u-')
                else:
                    tokens.append(expr[i])
                i += 1
            elif expr[i].isdigit():
                num_str = ''
                while i < len(expr) and expr[i].isdigit():
                    num_str += expr[i]
                    i += 1
                tokens.append(int(num_str))
            else:
                raise ValueError(f"Недопустимый символ: '{expr[i]}'")

        return tokens

    def _build_tree(self, expr):
        tokens = self._get_tokens(expr)
        if not tokens:
            raise ValueError("Пустое выражение")

        index = [0]

        def parse_primary():
            if index[0] >= len(tokens):
                raise ValueError("Неожиданный конец выражения")

            tok = tokens[index[0]]

            if tok == 'u-':
                index[0] += 1
                operand = parse_primary()
                return Node('u-', None, operand)

            if tok == '(':
                index[0] += 1
                node = parse_expression(0)
                if index[0] >= len(tokens) or tokens[index[0]] != ')':
                    raise ValueError("Ожидалась закрывающая скобка")
                index[0] += 1
                return node

            if isinstance(tok, int):
                index[0] += 1
                return Node(tok)

            raise ValueError(f"Неожиданный токен: {tok}")

        def parse_expression(min_precedence=0):
            """Рекурсивный парсинг выражения с учётом приоритетов бинарных операторов."""
            node = parse_primary()

            while (
                    index[0] < len(tokens)
                    and tokens[index[0]] in self.PRECEDENCE
                    and tokens[index[0]] != 'u-'
                    and self.PRECEDENCE[tokens[index[0]]] >= min_precedence
            ):
                op = tokens[index[0]]
                op_precedence = self.PRECEDENCE[op]
                index[0] += 1

                if op == '^':
                    right_precedence = op_precedence
                else:
                    right_precedence = op_precedence + 1

                right = parse_expression(right_precedence)
                node = Node(op, node, right)

            return node

        root = parse_expression()

        if index[0] < len(tokens):
            raise ValueError(f"Лишние токены в конце выражения: {tokens[index[0]:]}")

        return root

    def evaluate(self):

        def postorder_traversal(node):
            if node is None:
                return 0

            if node.is_number():
                return node.value

            if node.value == 'u-':
                return -postorder_traversal(node.right)

            left_val = postorder_traversal(node.left)
            right_val = postorder_traversal(node.right)

            if node.value == '+':
                return left_val + right_val
            elif node.value == '-':
                return left_val - right_val
            elif node.value == '*':
                return left_val * right_val
            elif node.value == '/':
                if right_val == 0:
                    raise ZeroDivisionError("Деление на ноль")
                return left_val / right_val
            elif node.value == '^':
                return left_val ** right_val
            else:
                raise ValueError(f"Неизвестный оператор: {node.value}")

        return postorder_traversal(self.root)

    def to_infix(self):

        def inorder_traversal(node, parent_precedence=0, is_right=False, parent_op=None):
            #Центрированный обход дерева (левый, корень, правый)
            if node is None:
                return ""

            if node.is_number():
                return str(node.value)

            if node.value == 'u-':
                right_str = inorder_traversal(node.right, self.PRECEDENCE['u-'], False, 'u-')
                if (node.right is not None and
                        node.right.is_operator() and
                        node.right.value != 'u-' and
                        self.PRECEDENCE.get(node.right.value, 0) < self.PRECEDENCE['u-']):
                    right_str = f"({right_str})"
                return f"-{right_str}"

            op_precedence = self.PRECEDENCE[node.value]
            left_str = inorder_traversal(node.left, op_precedence, False, node.value)
            right_str = inorder_traversal(node.right, op_precedence, True, node.value)

            result = f"{left_str} {node.value} {right_str}"

            need_brackets = False
            if parent_precedence > op_precedence:
                need_brackets = True
            elif parent_precedence == op_precedence:

                if node.value == '^' and not is_right:
                    need_brackets = True
                elif node.value != '^' and is_right:
                    need_brackets = True

            if need_brackets:
                result = f"({result})"

            return result

        return inorder_traversal(self.root)

    def to_prefix(self):

        def preorder_traversal(node):
            #Прямой обход дерева (корень, левый, правый)
            if node is None:
                return ""

            if node.is_number():
                return str(node.value)

            if node.value == 'u-':
                return f"- {preorder_traversal(node.right)}"

            left_str = preorder_traversal(node.left)
            right_str = preorder_traversal(node.right)

            return f"{node.value} {left_str} {right_str}"

        return preorder_traversal(self.root)

    def to_postfix(self):

        def postorder_traversal(node):
            #Обратный обход дерева (левый, правый, корень)
            if node is None:
                return ""

            if node.is_number():
                return str(node.value)

            if node.value == 'u-':
                return f"{postorder_traversal(node.right)} -"

            left_str = postorder_traversal(node.left)
            right_str = postorder_traversal(node.right)

            return f"{left_str} {right_str} {node.value}"

        return postorder_traversal(self.root)

    def visualize(self):

        def get_tree_lines(node, prefix="", is_last=True):
            if node is None:
                return []

            lines = []
            marker = "└── " if is_last else "├── "
            node_str = str(node.value) if node.is_number() else node.value
            lines.append(prefix + marker + node_str)

            new_prefix = prefix + ("    " if is_last else "│   ")

            children = []
            if node.left is not None:
                children.append(node.left)
            if node.right is not None:
                children.append(node.right)

            for i, child in enumerate(children):
                is_last_child = (i == len(children) - 1)
                child_lines = get_tree_lines(child, new_prefix, is_last_child)
                lines.extend(child_lines)

            return lines

        if self.root is None:
            return "Пустое дерево"

        lines = get_tree_lines(self.root, "", True)
        return "\n".join(lines)

    def __str__(self):
        return self.to_infix()

