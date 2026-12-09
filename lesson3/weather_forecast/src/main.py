import flet as ft
import requests

# 気象庁の天気コードを日本語テキスト(天候)に変換する辞書
WEATHER_CODE_MAP = {
    "100": "晴", "101": "晴時々曇", "102": "晴一時雨", "103": "晴時々雨", "104": "晴一時雪",
    "110": "晴後時々曇", "111": "晴後曇", "112": "晴後一時雨", "113": "晴後時々雨", "114": "晴後雨",
    "200": "曇", "201": "曇時々晴", "202": "曇一時雨", "203": "曇時々雨", "204": "曇一時雪",
    "210": "曇後時々晴", "211": "曇後晴", "212": "曇後一時雨", "213": "曇後時々雨", "214": "曇後雨",
    "300": "雨", "301": "雨時々晴", "302": "雨時々止む", "303": "雨時々雪",
    "311": "雨後晴", "313": "雨後曇", "314": "雨後雪",
    "400": "雪", "401": "雪時々晴", "402": "雪時々止む", "403": "雪時々雨",
    "411": "雪後晴", "413": "雪後曇", "414": "雪後雨",
}

# 気象庁の天気コードを受け取り、日本語の天気名に返す処理
def code_to_weather_text(code: str) -> str:
    # 辞書に完全一致する天気コードがあれば返し、なければおおまかな天気を返す
    if code in WEATHER_CODE_MAP:
        return WEATHER_CODE_MAP[code]
    # 辞書にない細かいコードは先頭1桁で大分類を返す
    prefix_map = {"1": "晴", "2": "曇", "3": "雨", "4": "雪"}
    return prefix_map.get(code[:1], f"天気コード: {code}")

# アプリ全体を動かす関数
def main(page: ft.Page):
    # アプリ情報(タイトル、外周余白、テーマ)
    page.title = "天気予報アプリ"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT

    # ヘッダー
    page.appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.WB_SUNNY_OUTLINED, color=ft.Colors.WHITE),
        title=ft.Text("天気予報", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
        bgcolor=ft.Colors.INDIGO_900,
    )

    # 右エリアの上部表示の見出しテキスト(最初は案内文)
    selected_area_title = ft.Text("左のリストから地域を選択してください", size=20, weight=ft.FontWeight.BOLD)
    # 右エリアに天気カードを並べるためのボックス
    forecast_row = ft.ResponsiveRow(spacing=15, run_spacing=15)

    # 地域がクリックされたときの処理
    def load_forecast(area_code: str, area_name: str):
        # 見出しを選択した地域に変更
        selected_area_title.value = f"{area_name} ({area_code}) の週間天気予報"
        # 画面更新&タイトルとカードの変更を反映
        forecast_row.controls.clear()
        page.update()

        # 選択された地域コードを埋め込んだ気象庁APIのURLを作成
        url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{area_code}.json"
        # 通信エラーや気象庁側にJSONが存在しない地域などエラーによるアプリ全体のクラッシュを防ぐため(エラー時は画面上に赤いエラーメッセージを残す)
        try:
            # urlやgetリクエストを送信
            res = requests.get(url, timeout=10)
            # 404や500などhttpエラーが帰ってきたら例外を発生させる
            res.raise_for_status()
            # 返ってきたJSONテキストをリストに変換
            data = res.json()

            # 返ってきたデータからの取り出し
            weekly = data[1] # 週間予報
            dates = weekly["timeSeries"][0]["timeDefines"] # 7日分の日付リスト
            weather_codes = weekly["timeSeries"][0]["areas"][0]["weatherCodes"] # 7日分の天気コードリスト
            temps_min = weekly["timeSeries"][1]["areas"][0]["tempsMin"] # 7日分の最低気温リスト
            temps_max = weekly["timeSeries"][1]["areas"][0]["tempsMax"] # 7日分の最高気温リスト

            # 取得した日数分、天気を読み込む
            for i in range(len(dates)):
                # 日付だけ取り出す
                date_str = dates[i][:10]
                # i日目の天気コードを取得
                code = weather_codes[i]
                # 天気コードを日本語に変換
                weather_text = code_to_weather_text(code)
                # 気温リストが日付より短い場合にエラーにならないようにチェックしてから取得
                t_min = temps_min[i] if i < len(temps_min) else ""
                t_max = temps_max[i] if i < len(temps_max) else ""

                # 天気コードを用いて気象庁公式の天気アイコン取得用のURLを作成
                icon_url = f"https://www.jma.go.jp/bosai/forecast/img/{code}.svg"

                # 1日分の天気カードを組み立て
                card = ft.Container(
                    # 画面幅に応じたカード幅
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
                    # カードの背景色
                    bgcolor=ft.Colors.WHITE,
                    # 角を丸くする
                    border_radius=12,
                    # カードの内側の余白を作る
                    padding=16,
                    # 薄い影をつけて浮き上がっているようなデザインにする
                    shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.BLACK_12),
                    # カードの中身を縦に並べる
                    content=ft.Column(
                        # 中身を(左右)中央揃えにする
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        # 空白を作る
                        spacing=8,
                        controls=[
                            # 日付テキスト
                            ft.Text(date_str, size=14, weight=ft.FontWeight.W_500),
                            # 天気アイコン画像
                            ft.Image(src=icon_url, width=64, height=64),
                            # 日本語の天気名
                            ft.Text(weather_text, size=13, text_align=ft.TextAlign.CENTER),
                            # 最低気温/最高気温と横並びにする
                            ft.Row(
                                # 横方向に中央揃え
                                alignment=ft.MainAxisAlignment.CENTER,
                                controls=[
                                    # 最低気温
                                    ft.Text(f"{t_min}°C", color=ft.Colors.BLUE_700, weight=ft.FontWeight.BOLD),
                                    # 区切り文字
                                    ft.Text("/"),
                                    # 最高気温
                                    ft.Text(f"{t_max}°C", color=ft.Colors.RED_700, weight=ft.FontWeight.BOLD),
                                ],
                            ),
                        ],
                    ),
                )
                # 作った1日分のカードを、右エリアのボックスに追加
                forecast_row.controls.append(card)

        except Exception as e: # エラー発生時
            # エラーの内容を赤文字で表示
            forecast_row.controls.append(ft.Text(f"データの取得に失敗しました: {e}", color=ft.Colors.RED))

        # 追加した全カードを画面に表示
        page.update()


    # 左側のサイドバーの中身を入れる縦の列(はみ出たらスクロール可)
    area_list_column = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, spacing=0)

    # 気象庁の地域リストAPIのURL
    area_url = "http://www.jma.go.jp/bosai/common/const/area.json"
    # 地域リストを取得して辞書に変換
    area_data = requests.get(area_url).json()
    # 地方区分(関東甲信地方、東北地方など)データを取り出す
    centers = area_data["centers"]
    # 都道府県、予報区(東京都、埼玉県など)データを取り出す
    offices = area_data["offices"]

    # 全国の地方区分を1つずつ取り出し、開閉式メニュー作成
    for center_code, center_info in centers.items():
        # その地方に属する都道府県リストを一時保存するためのリスト
        pref_tiles = []
        # その地域に属する地域コードを1つずつ確認
        for office_code in center_info["children"]:
            # 取り出したコードが都道府県一覧に実在する場合だけクリック可能な項目を作成
            if office_code in offices:
                # 都道府県名を取り出す
                office_name = offices[office_code]["name"]
                # 1つの都道府県を表す行を作って箱に追加
                pref_tiles.append(
                    ft.ListTile(
                        # 都道府県名
                        title=ft.Text(office_name, color=ft.Colors.WHITE, size=14),
                        # 地域コード
                        subtitle=ft.Text(office_code, color=ft.Colors.WHITE_70, size=12),
                        # クリックされた時に右エリアに天気を表示(load_forecast)
                        on_click=lambda e, code=office_code, name=office_name: load_forecast(code, name),
                    )
                )

        # 地方ごとのアコーディオンメニューを作成し、サイドバーに追加
        area_list_column.controls.append(
            ft.ExpansionTile(
                # 地方名
                title=ft.Text(center_info["name"], color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                # 地方コード
                subtitle=ft.Text(center_code, color=ft.Colors.WHITE_70, size=12),
                # 開いた時の矢印アイコンの色
                icon_color=ft.Colors.WHITE,
                # 閉じた時の矢印アイコンの色
                collapsed_icon_color=ft.Colors.WHITE_70,
                # 開いた時に表示される都道府県リストをセット
                controls=pref_tiles,
            )
        )

    # 画面全体の左右レイアウト
    page.add(
        # 左サイドバーと右のメインバーを横並びに配置
        ft.Row(
            # ウィンドウの高さ・幅いっぱいに広げる
            expand=True,
            # 左右のエリアの間の隙間を無くす
            spacing=0,
            controls=[
                # 左サイドバー
                ft.Container(
                    # 横幅
                    width=260,
                    # 背景色
                    bgcolor=ft.Colors.BLUE_GREY_700,
                    # 上側の余白
                    padding=ft.Padding.only(top=10),
                    # 中身に作成した地域リストを入れる
                    content=area_list_column,
                ),
                # 右メインエリア
                ft.Container(
                    # 左のサイドバー以外の横幅全て使う
                    expand=True,
                    # 背景色
                    bgcolor=ft.Colors.BLUE_GREY_100,
                    # 内側の上下左右の余白
                    padding=24,
                    # 見出しとカード一覧を縦に並べる
                    content=ft.Column(
                        # カードが縦にはみ出した場合、スクロールできるようにする
                        scroll=ft.ScrollMode.AUTO,
                        controls=[
                            # 選択中の地域名タイトル
                            selected_area_title,
                            # 透明な区切り線
                            ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                            # 天気カードを並べる
                            forecast_row,
                        ],
                    ),
                ),
            ],
        )
    )

ft.run(main)
