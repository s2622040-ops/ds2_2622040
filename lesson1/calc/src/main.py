from dataclasses import field
import flet as ft


@ft.control
# 一括でボタンの大きさを設定するために計算機のボタンを設定する
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)

# ボタンごとの色を設定する
@ft.control
class DigitButton(CalcButton): #数字用ボタン
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE

@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE

@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK

@ft.control
class MathButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.GREEN
    color: ft.Colors = ft.Colors.WHITE
@ft.control
class CalcApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 430
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", size=20, color=ft.Colors.WHITE) # 計算結果を格納
        self.content = ft.Column(
            controls=[
                    ft.Row(controls=[self.result],alignment=ft.MainAxisAlignment.END),
                    ft.Row(
                        controls=[
                            ExtraActionButton(content="AC",on_click=self.button_clicked),
                            ExtraActionButton(content="+/-",on_click=self.button_clicked),
                            ExtraActionButton(content="%",on_click=self.button_clicked),
                            ActionButton(content="/",on_click=self.button_clicked),
                            MathButton(content="√",on_click=self.button_clicked)
                        ]
                    ),
                    ft.Row(
                        controls=[
                            DigitButton(content="7",on_click=self.button_clicked),
                            DigitButton(content="8",on_click=self.button_clicked),
                            DigitButton(content="9",on_click=self.button_clicked),
                            ActionButton(content="*",on_click=self.button_clicked),
                            MathButton(content="x²",on_click=self.button_clicked)
                        ]
                    ),
                    ft.Row(
                        controls=[
                            DigitButton(content="4",on_click=self.button_clicked),
                            DigitButton(content="5",on_click=self.button_clicked),
                            DigitButton(content="6",on_click=self.button_clicked),
                            ActionButton(content="-",on_click=self.button_clicked),
                            MathButton(content="1/x",on_click=self.button_clicked)
                        ]
                    ),
                    ft.Row(
                        controls=[
                            DigitButton(content="1",on_click=self.button_clicked),
                            DigitButton(content="2",on_click=self.button_clicked),
                            DigitButton(content="3",on_click=self.button_clicked),
                            ActionButton(content="+",on_click=self.button_clicked),
                            MathButton(content="x³",on_click=self.button_clicked)
                        ]
                    ),
                    ft.Row(
                        controls=[
                            DigitButton(content="0", expand=2,on_click=self.button_clicked),
                            DigitButton(content=".",on_click=self.button_clicked),
                            ActionButton(content="=",on_click=self.button_clicked),
                            MathButton(content="xʸ",on_click=self.button_clicked)
                        ]
                    ),
            ]
        )

    # ボタンがクリックされたときの処理
    def button_clicked(self, e):
        # クリックされたボタンの内容を取得する
        data = e.control.content
        print(f"Button clicked: data = {data}")

        # 計算結果がエラーの場合、またはACボタンが押された場合はリセットする
        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()
        # 数字ボタンが押された場合の処理
        elif data in ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else: 
                self.result.value = self.result.value + data
        # 演算子ボタンが押された場合の処理
        elif data in ("+", "-", "*", "/", "xʸ"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = "0"
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True
        # 等号ボタンが押された場合の処理
        elif data in ("="):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()
        #  パーセントボタンが押された場合の処理
        elif data in ("%"):
            self.result.value = float(self.result.value) / 100
            self.reset()
        # 正負ボタンが押された場合の処理
        elif data in ("+/-"):
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)
            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )
        # 単項演算子ボタンが押された場合の処理
        elif data in ("√", "x²", "1/x", "x³"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), data
            )

        self.update()



    # 計算結果を整形する関数
    def format_number(self, num):
        # 小数点以下が0の場合は整数に変換する
        if num % 1 == 0:
            return int(num)
        else: 
            return num

    # 計算を行う関数
    def calculate(self, operand1, operand2, operator):
        if operator == "+": # 足し算
            return self.format_number(operand1 + operand2)
        elif operator == "-": # 引き算
            return self.format_number(operand1 - operand2)
        elif operator == "*": # 掛け算
            return self.format_number(operand1 * operand2)
        elif operator == "/": # 割り算
            if operand2 == 0: # 割る数が0の場合はエラーを返す
                return "Error"
            else:
                return self.format_number(operand1 / operand2)
        elif operator == "√": # 平方根
            if operand2 < 0: # 負の数の平方根はエラーを返す
                return "Error"
            else:
                return self.format_number(operand2 ** 0.5)
        elif operator == "x²": # 2乗
            return self.format_number(operand2 ** 2)
        elif operator == "1/x": # 逆数
            if operand2 == 0: # 割る数が0の場合はエラーを返す
                return "Error"
            else:
                return self.format_number(1 / operand2)
        elif operator == "x³": # 3乗
            return self.format_number(operand2 ** 3)
        elif operator == "xʸ": # y乗
            if operand1 == 0 and operand2 < 0: # 0に負の累乗(分母が0)をエラーにする
                return " Error"
            if operand1 < 0 and operand2 % 1 != 0: # 負の数に小数の累乗(平方根など)をエラーにする
                return "Error"
            try:
                return self.format_number(operand1 ** operand2)
            except OverflowError: # 計算結果が大きすぎる場合はエラーを返す
                return "Error"
        
    # リセットする関数
    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"

    calc = CalcApp()

    page.add(calc)


if __name__ == "__main__":
    ft.run(main)
