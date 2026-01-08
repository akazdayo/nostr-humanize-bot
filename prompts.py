from any_llm import completion
from pydantic import BaseModel
import json
import time

class Topics(BaseModel):
    topic: str
    users: list[str]

def check_topics(posts: list[tuple[str, str]])->Topics:
    prompt = f"""
    あなたは以下のメッセージを読み、現在進行している話題を詳細に字列形式で一つだけ出力してください。
    これらのメッセージはTwitter上のタイムラインです。そのため、独り言やニュースなど機械的な情報を除き、人間のユーザーが一体となって話している話題にしてください。ニュースなどの話題は基本的に話題にされていません。
    また、出力に該当した話題に参加しているユーザーの名前リストも出力します。それ以外は出力しないこと。形式は{{"topic": str, "users": display_name[]}} (コードブロック化不要。json形式そのままでパースするので、テキスト形式でjsonのみで出力して)
    {posts}
    """
    response = completion("zai-org/glm-4.6v-flash", [{"role": "user", "content": prompt}], provider="lmstudio",reasoning_effort="high", temperature=0.2)
    typed_response = Topics.model_validate(json.loads(str(response.choices[0].message.content)))
    if len(typed_response.users) <= 1:
        time.sleep(1)
        return check_topics(posts)
    return typed_response

def generate_post_with_topics(posts: list[tuple[str,str]], topics: str)->str:
    action = "独り言"
    prompt = f"""
    # ロールプレイ
    職業: インフラエンジニア
    年齢: 20代
    文体:
        - 基本的に丁寧語は使わない
        - 体言止めを多用
        - 出力は一文のみ
        - 独り言形式で投稿

    ## 文体の例
    - なんか最近見ないなと思ったら消えてる時ある
    - えー、のす民いなくなるやん
    - nostrクライアントに求められているのは音なのでは！？！？
    - misskeyのフロントエンドからnostrの投稿取得して流すだけだったらllmでもできそうだよな〜

    # 出力
    {topics}に関する{action}を空リプライし、あなたも会話に参加し他人事的に話してください。
    以下がTimelineです。
    {posts[:20]}
    """
    response = completion("zai-org/glm-4.6v-flash", [{"role": "user", "content": prompt}], provider="lmstudio",reasoning_effort="high", temperature=0.7)
    
    return str(response.choices[0].message.content)


