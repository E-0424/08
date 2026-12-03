from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ
from datetime import datetime # 日付を扱うためのライブラリ

app = Flask(__name__)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():

    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    
    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    # リストの中からランダムに選ぶ
    cpu = random.choice(["rock", "scissor", "paper"])

    # 接待モード（チェックが入っているときだけ "on" が送られてくる。外れていると None）
    is_settai = request.form.get("is_settai")
    if is_settai:
        # 後出し（未選択）でも、グーを出したことにする
        if hand is None:
            hand = "rock"
        # プレイヤーの手に必ず負ける手をCPUに出させる
        if hand == "rock":
            cpu = "scissor"
        elif hand == "scissor":
            cpu = "paper"
        elif hand == "paper":
            cpu = "rock"

    # じゃんけん処理
    is_win = False  # プレイヤーが勝ったときだけ True にする
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいても良い
    return render_template('janken_play.html',
                           result_message=result_message,
                           name=name,
                           hand=hand,
                           cpu=cpu,
                           is_win=is_win)


# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


# 5. 占いデータ送信先と占い結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():

    # <input type="text" id="your_name" name="name">
    # 前後の空白を取り除く（スペースだけの入力も未入力として扱うため）
    name = request.form.get("name", "").strip()

    # <input type="date" id="birthday" name="birthday">（"2005-04-01" の形で届く）
    birthday = request.form.get("birthday", "")

    # 入力不備のときの結果（占い結果は1）
    uranai_rank = 1
    uranai_message = "入力不備で占えませんでした"
    is_error = True

    # 名前が未入力なら占わない
    if name:
        try:
            # 生年月日を yyyyMMdd 形式の数値にする
            # （未入力や日付に変換できない形式のときは ValueError が発生する）
            birth_date = datetime.strptime(birthday, "%Y-%m-%d")
            birth_int = int(birth_date.strftime("%Y%m%d"))

            # 現在日付を yyyyMMdd 形式の数値にする
            today_int = int(datetime.now().strftime("%Y%m%d"))

            # 占いの計算
            results_table = [5, 1, 3, 2, 4]
            diff = abs(today_int - birth_int)  # 減算結果の絶対値
            index = (diff * len(name)) % 5     # 名前の文字数を掛けて5で割った余り
            uranai_rank = results_table[index]  # 1〜5の数値が入る
            is_error = False

            # 5段階それぞれのメッセージ
            if uranai_rank == 5:
                uranai_message = "最高の一日になります！何事もうまくいくでしょう。"
            elif uranai_rank == 4:
                uranai_message = "良いことがありそうです。積極的に行動しましょう。"
            elif uranai_rank == 3:
                uranai_message = "平穏な一日です。いつも通りのペースを大切に。"
            elif uranai_rank == 2:
                uranai_message = "少し注意が必要な日です。忘れ物に気をつけましょう。"
            else:
                uranai_message = "今日は無理をせず、ゆっくり休むのが吉です。"
        except ValueError:
            # 生年月日が未入力、または日付に変換できなかった
            pass

    return render_template('uranai_play.html',
                           name=name,
                           birthday=birthday,
                           uranai_rank=uranai_rank,
                           uranai_message=uranai_message,
                           is_error=is_error)


if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=8888, debug=True)
