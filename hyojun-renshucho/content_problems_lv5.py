# Lv5 フロー①：レコードトリガーフロー の問題

COMMON = {'level': 5, 'language': 'ja', 'source': 'original', 'memo_ids': [], 'learned_ids': []}

FLOW_TYPE_NOTE = '''- `List has no rows for assignment to SObject`：その API 参照名のフローがない。フローの API 参照名を確かめる
- 「フローが有効」の確認で止まる：フローを保存しただけで、**有効化**していない'''

S5_01 = {
    'id': 'S5-01',
    'title': '保存前か、保存後か（6つの場面）',
    'type': 'choose', 'skills': ['ADM-FLOW-01'], 'difficulty': 1, 'minutes': 15, 'environment': 'none',
    'goal': [1],
    'focus': '「保存するレコード自身を変えるなら保存前、ほかのレコードを作る・変えるなら保存後」で選ぶ',
    'question': r'''## 問題
レコードトリガーフローを作るときは、最初に「**いつ動かすか**」を2つから選ぶ。

| 選択肢 | フロービルダーでの名前 | 動くタイミング |
|---|---|---|
| **保存前** | 高速項目更新（Fast Field Updates） | レコードがデータベースに保存される**直前** |
| **保存後** | アクションと関連レコード（Actions and Related Records） | レコードが保存された**直後** |

次の①〜⑥の自動処理は、保存前・保存後のどちらで作るか。理由も1行で書きなさい。

| | 作りたい自動処理 |
|---|---|
| ① | 申請を保存したとき、品名の前後にある空白を取り除く |
| ② | 申請が「承認済み」になったら、経理に「発注する」の ToDo を作る |
| ③ | 金額が10万円以上なら、申請の「部長承認が必要」にチェックを入れる |
| ④ | 申請が作られたら、仕入先（取引先）の「最終申請日」に今日の日付を入れる |
| ⑤ | 申請の状態が「承認済み」なら、申請の「承認日」に今日の日付を入れる |
| ⑥ | 申請が「却下」になったら、申請者にメールを送る |

## 確認方法
紙に答えを書いてから、解答と照らし合わせる。①〜⑥がすべて合っていれば正解。
''',
    'answer': r'''## 答え
| | 答え | 理由 |
|---|---|---|
| ① | **保存前** | 保存する申請**自身**の項目を変える |
| ② | **保存後** | 申請とは**別のレコード**（ToDo）を作る |
| ③ | **保存前** | 申請自身の項目を変える |
| ④ | **保存後** | 申請とは**別のレコード**（取引先）を変える |
| ⑤ | **保存前** | 申請自身の項目を変える |
| ⑥ | **保存後** | メールの送信（アクション）は、保存前では使えない |

## 解説
### ポイント
- **保存前で変えた値は、そのまま一緒に保存される**。もう一度保存し直さないので、速く、ほかの自動処理も二重に動かない
- **保存前でできるのは「保存するレコード自身の項目を変える」ことだけ**。ほかのレコードの作成・更新、メール送信などのアクションは保存後でしか使えない
- **保存後で、保存したレコード自身を更新することもできる**。ただし保存をもう一度やり直すので遅く、ほかの自動処理がもう一度動く。自身の項目を変えるなら保存前にする
- 迷ったら「**変えたいのは、保存しているこのレコード？ それ以外？**」と考える

### よくある間違い
- ③⑤を「チェックを入れるのも保存の一種だから保存後」と考える
- ②を保存前で作ろうとして、「レコードを作成」の要素が出てこず困る

### 調べ先
- ヘルプ「レコードトリガーフローの最適化（高速項目更新とアクションと関連レコード）」
''',
}

S5_02 = {
    'id': 'S5-02',
    'title': '申請を作ったら、申請日に今日を入れる（保存前）',
    'type': 'build', 'skills': ['ADM-FLOW-01'], 'difficulty': 1, 'minutes': 20, 'environment': 'org',
    'goal': [1],
    'focus': '保存前のレコードトリガーフローで、保存するレコード自身の項目に値を入れる',
    'question': r'''## 問題
申請をいつ出したのかがわからない、と経理部から言われた。
申請が**作られたとき**に、申請日に**今日の日付**が自動で入るようにしなさい。

## 使う名前
| 何を作るか | 表示ラベル | API 参照名 | 種類 |
|---|---|---|---|
| 項目（購入申請） | 申請日 | `RequestedDate__c` | 日付 |
| フロー | 購入申請 申請日の設定 | `PurchaseRequest_SetRequestedDate` | レコードトリガーフロー |

## 要件
- オブジェクト：購入申請
- 動かすとき：レコードが**作成されたとき**だけ
- **保存前**（高速項目更新）で作る
- 申請日に今日の日付を入れる
- 作ったら有効化する

## 確認方法
匿名実行で、次のコードを動かす。

```apex
Savepoint beforeTest = Database.setSavepoint();

FlowDefinitionView flow = [
    SELECT IsActive, TriggerType FROM FlowDefinitionView
    WHERE ApiName = 'PurchaseRequest_SetRequestedDate'
];
Assert.isTrue(flow.IsActive, 'フローが有効');
Assert.areEqual('RecordBeforeSave', flow.TriggerType, '保存前のフロー');

PurchaseRequest__c request = new PurchaseRequest__c(ItemName__c = 'モニター', Amount__c = 30000);
insert request;
request = [SELECT RequestedDate__c FROM PurchaseRequest__c WHERE Id = :request.Id];
Assert.areEqual(Date.today(), request.RequestedDate__c, '作ったときに申請日が今日になる');

Database.rollback(beforeTest);
System.debug('すべて正解です');
```

''' + FLOW_TYPE_NOTE + r'''
- `RecordAfterSave` で止まる：保存後で作っている。作り直すときは、新しいフローを作る（保存前・保存後は、作ったあとから変えられない）

## ヒント
<details>
<summary>ヒント1（作り始め）</summary>

設定 → クイック検索「**フロー**」→ 新規フロー →「レコードトリガーフロー」。
開始の画面で、オブジェクト「購入申請」、トリガー「レコードが作成された」、最適化「**高速項目更新**」を選ぶ。
</details>

<details>
<summary>ヒント2（今日の日付）</summary>

「レコードを更新」の要素ではなく、「**割り当て**」の要素で `$Record` の項目に値を入れる。保存前は、`$Record` に入れた値がそのまま保存される。
今日の日付は、グローバル変数の `{!$Flow.CurrentDate}`。
</details>
''',
    'answer': r'''## 手順の例
1. オブジェクトマネージャ → 購入申請 → 項目とリレーション → 新規：日付「申請日」`RequestedDate__c`
2. 設定 → フロー → 新規フロー → レコードトリガーフロー
3. 開始：オブジェクト「購入申請」、トリガー「レコードが作成された」、条件なし、最適化「高速項目更新」
4. 「割り当て」要素を追加：`{!$Record.RequestedDate__c}` ＝（等しい）`{!$Flow.CurrentDate}`
5. 保存：表示ラベル「購入申請 申請日の設定」、API 参照名 `PurchaseRequest_SetRequestedDate`
6. 有効化

## 解説
### ポイント
- **保存前のフローでは、`$Record`（保存しようとしているレコード）に「割り当て」で値を入れるだけ**でよい。「レコードを更新」の要素は要らない。入れた値は、そのまま一緒に保存される
- 「作成されたとき」だけにしたので、あとで申請を編集しても申請日は変わらない
- 保存前・保存後の選択は、フローを作ったあとからは変えられない。間違えたら作り直す

### よくある間違い
- 保存後で作り、「レコードを更新」で自分自身を更新する。動くが、保存をもう一度やり直すので遅い
- 有効化を忘れて「動かない」と悩む

### 調べ先
- ヘルプ「レコードトリガーフローの作成」「フローのグローバル変数（$Flow.CurrentDate）」
''',
}

S5_03 = {
    'id': 'S5-03',
    'title': '金額が10万円以上なら「部長承認が必要」に印を付ける（決定要素）',
    'type': 'build', 'skills': ['ADM-FLOW-03'], 'difficulty': 2, 'minutes': 25, 'environment': 'org',
    'goal': [2],
    'focus': '「決定」要素で条件ごとに道を分け、それぞれで違う値を入れる',
    'question': r'''## 問題
10万円以上の申請は、部長の承認も必要になった（Lv7 の承認プロセスで使う）。
金額を見て、「部長承認が必要」にチェックを入れたり外したりするフローを作りなさい。

## 使う名前
| 何を作るか | 表示ラベル | API 参照名 | 種類 |
|---|---|---|---|
| 項目（購入申請） | 部長承認が必要 | `NeedsManagerApproval__c` | チェックボックス（デフォルト：オフ） |
| フロー | 購入申請 部長承認の判定 | `PurchaseRequest_CheckManagerApproval` | レコードトリガーフロー |

## 要件
- 動かすとき：レコードが**作成または更新されたとき**（金額はあとから直されることがあるため）
- 保存前で作る
- 金額が **100,000 以上** なら「部長承認が必要」をオン、**それ以外**（10万円未満・金額が空）ならオフにする
- 作ったら有効化する

## 確認方法
```apex
Savepoint beforeTest = Database.setSavepoint();

FlowDefinitionView flow = [
    SELECT IsActive, TriggerType FROM FlowDefinitionView
    WHERE ApiName = 'PurchaseRequest_CheckManagerApproval'
];
Assert.isTrue(flow.IsActive, 'フローが有効');
Assert.areEqual('RecordBeforeSave', flow.TriggerType, '保存前のフロー');

PurchaseRequest__c expensive = new PurchaseRequest__c(ItemName__c = 'ノートパソコン', Amount__c = 150000);
PurchaseRequest__c boundary = new PurchaseRequest__c(ItemName__c = 'プリンター', Amount__c = 100000);
PurchaseRequest__c cheap = new PurchaseRequest__c(ItemName__c = 'マウス', Amount__c = 3000);
PurchaseRequest__c noAmount = new PurchaseRequest__c(ItemName__c = '見積もり待ち');
List<PurchaseRequest__c> requests = new List<PurchaseRequest__c>{ expensive, boundary, cheap, noAmount };
insert requests;

Map<Id, PurchaseRequest__c> saved = new Map<Id, PurchaseRequest__c>([
    SELECT NeedsManagerApproval__c FROM PurchaseRequest__c WHERE Id IN :requests
]);
Assert.isTrue(saved.get(expensive.Id).NeedsManagerApproval__c, '15万円はオン');
Assert.isTrue(saved.get(boundary.Id).NeedsManagerApproval__c, 'ちょうど10万円もオン');
Assert.isFalse(saved.get(cheap.Id).NeedsManagerApproval__c, '3千円はオフ');
Assert.isFalse(saved.get(noAmount.Id).NeedsManagerApproval__c, '金額が空ならオフ');

// あとから金額を下げたら、オフに戻る
expensive.Amount__c = 80000;
update expensive;
expensive = [SELECT NeedsManagerApproval__c FROM PurchaseRequest__c WHERE Id = :expensive.Id];
Assert.isFalse(expensive.NeedsManagerApproval__c, '金額を8万円に直したらオフ');

Database.rollback(beforeTest);
System.debug('すべて正解です');
```

''' + FLOW_TYPE_NOTE + r'''

## ヒント
<details>
<summary>ヒント1（決定要素）</summary>

「決定」要素で結果（道）を1つ作る：`{!$Record.Amount__c}` 次の値以上 `100000`。
決定要素には、どの条件にも当てはまらないときの道（デフォルトの結果）が自動でできる。それぞれの道の先に「割り当て」を置く。
</details>

<details>
<summary>ヒント2（金額が空のとき）</summary>

金額が空（null）のとき、「100000 以上」は当てはまらないので、デフォルトの結果に進む。
デフォルトの結果でオフ（`{!$GlobalConstant.False}`）を入れれば、空のときもオフになる。
</details>
''',
    'answer': r'''## 手順の例
1. チェックボックス項目「部長承認が必要」`NeedsManagerApproval__c` を作る（デフォルト：オフ）
2. 新規フロー → レコードトリガーフロー：購入申請、「レコードが作成または更新された」、条件なし、高速項目更新
3. 「決定」要素：結果「10万円以上」＝ `{!$Record.Amount__c}` 次の値以上 `100000`。デフォルトの結果の名前は「10万円未満」
4. 「10万円以上」の先に割り当て：`{!$Record.NeedsManagerApproval__c}` ＝ `{!$GlobalConstant.True}`
5. 「10万円未満」の先に割り当て：`{!$Record.NeedsManagerApproval__c}` ＝ `{!$GlobalConstant.False}`
6. 保存（`PurchaseRequest_CheckManagerApproval`）→ 有効化

## 解説
### ポイント
- **決定要素は if / else と同じ**。上の結果から順に条件を見て、最初に当てはまった道に進む。どれにも当てはまらなければデフォルトの結果に進む
- **「オンにする」だけでなく「オフに戻す」道も作る**。金額をあとから下げたときにオンのまま残らないように、どちらの道でも値を入れる
- 「作成または更新」で動かすと、金額を直したときにも判定し直せる。保存前なので、保存のたびに動いても速い
- 境目（ちょうど10万円）を「以上」にするか「より大きい」にするかで結果が変わる。要件の「以上」を読み落とさない

### よくある間違い
- オンにする道だけ作り、金額を下げてもチェックが残る
- 「次の値より大きい」を選び、ちょうど10万円がオフになる

### 調べ先
- ヘルプ「フロー要素：決定」
''',
}

S5_04 = {
    'id': 'S5-04',
    'title': '「承認済み」になったときだけ、発注の ToDo を作る（保存後）',
    'type': 'build', 'skills': ['ADM-FLOW-03'], 'difficulty': 2, 'minutes': 30, 'environment': 'org',
    'goal': [3],
    'focus': '保存後のフローで、保存したレコードに関連する別のレコード（ToDo）を作る',
    'question': r'''## 問題
申請が承認されたら、申請の所有者が発注を忘れないように、ToDo を自動で作りたい。

## 使う名前
| 何を作るか | 表示ラベル | API 参照名 | 種類 |
|---|---|---|---|
| フロー | 購入申請 発注 ToDo の作成 | `PurchaseRequest_CreateOrderTask` | レコードトリガーフロー |

## 要件
- 動かすとき：レコードが**作成または更新されたとき**、状態（`Status__c`）が「承認済み」なら
- 開始条件の「フローを実行するタイミング」は、「**条件の要件を満たすようにレコードが更新されたときのみ**」を選ぶ（理由は S5-05 で扱う）
- **保存後**（アクションと関連レコード）で作る
- 次の ToDo を1件作る

| ToDo の項目 | 入れる値 |
|---|---|
| 件名 | `発注する：` ＋ 品名（例：`発注する：ノートパソコン`） |
| 期日 | 申請の購入希望日 |
| 関連先（WhatId） | その申請 |
| 割り当て先（OwnerId） | 申請の所有者 |

## 確認方法
```apex
Savepoint beforeTest = Database.setSavepoint();

FlowDefinitionView flow = [
    SELECT IsActive, TriggerType FROM FlowDefinitionView
    WHERE ApiName = 'PurchaseRequest_CreateOrderTask'
];
Assert.isTrue(flow.IsActive, 'フローが有効');
Assert.areEqual('RecordAfterSave', flow.TriggerType, '保存後のフロー');

Date neededBy = Date.today().addDays(10);
PurchaseRequest__c request = new PurchaseRequest__c(
    ItemName__c = 'ノートパソコン', Amount__c = 150000, NeededBy__c = neededBy, Status__c = '申請中'
);
insert request;
Assert.areEqual(0, [SELECT COUNT() FROM Task WHERE WhatId = :request.Id], '申請中では ToDo を作らない');

request.Status__c = '承認済み';
update request;

List<Task> tasks = [SELECT Subject, ActivityDate, OwnerId FROM Task WHERE WhatId = :request.Id];
Assert.areEqual(1, tasks.size(), '承認済みになったら ToDo を1件作る');
Assert.areEqual('発注する：ノートパソコン', tasks[0].Subject, '件名');
Assert.areEqual(neededBy, tasks[0].ActivityDate, '期日は購入希望日');
Assert.areEqual(UserInfo.getUserId(), tasks[0].OwnerId, '割り当て先は申請の所有者');

Database.rollback(beforeTest);
System.debug('すべて正解です');
```

''' + FLOW_TYPE_NOTE + r'''
- `ToDo を1件作る` で 0 件：開始条件の「承認済み」の書き方（選択リストの値）か、ToDo の関連先（WhatId）を確かめる

## ヒント
<details>
<summary>ヒント1（件名を組み立てる）</summary>

新規リソースで「**数式**」（データ型：テキスト）を作る：`'発注する：' & {!$Record.ItemName__c}`。
「レコードを作成」で、件名にこの数式を入れる。
</details>

<details>
<summary>ヒント2（ToDo の項目）</summary>

「レコードを作成」→ オブジェクト「ToDo」→ 項目を1つずつ指定する。
`ActivityDate` ＝ `{!$Record.NeededBy__c}`、`WhatId` ＝ `{!$Record.Id}`、`OwnerId` ＝ `{!$Record.OwnerId}`、`Subject` ＝ 数式。
保存後のフローなので、`$Record.Id` に申請の Id が入っている。
</details>
''',
    'answer': r'''## 手順の例
1. 新規フロー → レコードトリガーフロー：購入申請、「レコードが作成または更新された」
2. 条件：`Status__c` 次の文字列と一致する `承認済み`。フローを実行するタイミング：「条件の要件を満たすようにレコードが更新されたときのみ」
3. 最適化：「アクションと関連レコード」
4. 数式リソース `orderTaskSubject`（テキスト）：`'発注する：' & {!$Record.ItemName__c}`
5. 「レコードを作成」：ToDo、項目を個別に設定
   - Subject ＝ `{!orderTaskSubject}`、ActivityDate ＝ `{!$Record.NeededBy__c}`、WhatId ＝ `{!$Record.Id}`、OwnerId ＝ `{!$Record.OwnerId}`
6. 保存（`PurchaseRequest_CreateOrderTask`）→ 有効化

## 解説
### ポイント
- **ほかのレコードを作るのは保存後**。保存後のフローでは、保存したレコードの Id（`$Record.Id`）が使えるので、ToDo の関連先に入れられる
- **ToDo は「関連先（WhatId）」で申請にひも付く**。申請の画面の「活動」に表示される（S1-00 で「活動を許可」にしたのはこのため）
- 開始条件で「承認済みのとき」に絞るので、フローの中で状態を確かめる決定要素は要らない
- 件名のように値を組み立てるときは、**数式リソース**を作って使う

### よくある間違い
- 保存前で作ろうとして、「レコードを作成」が選べない（S5-01）
- 割り当て先を指定せず、フローを動かしたユーザー（申請を更新した人）に ToDo が付く

### 調べ先
- ヘルプ「フロー要素：レコードを作成」「フローの数式リソース」
''',
}

S5_05 = {
    'id': 'S5-05',
    'title': '保存するたびに ToDo が増えるフローを直す（開始条件）',
    'type': 'fix', 'skills': ['ADM-FLOW-02'], 'difficulty': 2, 'minutes': 25, 'environment': 'org',
    'goal': [4],
    'focus': '開始条件の「いつ実行するか」の2つの違いを知り、条件が「変わったときだけ」動かす',
    'question': r'''## 問題
前の担当者が、申請が却下されたときに申請者へ ToDo を作るフローを作った。
ところが現場から「**却下された申請の品名を直して保存したら、同じ ToDo がもう1件できた**」と連絡が来た。

まず、前の担当者が作ったとおりにフローを作り、確認コードで失敗することを確かめる。
そのあとで、原因を突き止めて直しなさい。

## 使う名前
| 何を作るか | 表示ラベル | API 参照名 | 種類 |
|---|---|---|---|
| フロー | 購入申請 却下 ToDo の作成 | `PurchaseRequest_CreateRejectedTask` | レコードトリガーフロー |

## 前の担当者が作ったフロー（まず、このとおりに作る）
| 設定 | 値 |
|---|---|
| オブジェクト | 購入申請 |
| トリガー | レコードが作成または更新された |
| 条件 | `Status__c` 次の文字列と一致する `却下` |
| フローを実行するタイミング | **レコードが更新され、条件の要件を満たすたび** |
| 最適化 | アクションと関連レコード（保存後） |
| 処理 | ToDo を作成：件名 `却下理由を確認する`、関連先 `{!$Record.Id}`、割り当て先 `{!$Record.OwnerId}` |

## 要件（直したあと）
- 申請が「却下」**になったとき**に、ToDo を1件だけ作る
- 却下のまま、ほかの項目を直して保存しても、ToDo は増えない

## 確認方法
```apex
Savepoint beforeTest = Database.setSavepoint();

PurchaseRequest__c request = new PurchaseRequest__c(ItemName__c = 'タブレット', Amount__c = 60000, Status__c = '申請中');
insert request;

request.Status__c = '却下';
update request;
Assert.areEqual(1, [SELECT COUNT() FROM Task WHERE WhatId = :request.Id AND Subject = '却下理由を確認する'],
    '却下になったら ToDo を1件作る');

// 却下のまま、品名だけ直す
request.ItemName__c = 'タブレット（10インチ）';
update request;
Assert.areEqual(1, [SELECT COUNT() FROM Task WHERE WhatId = :request.Id AND Subject = '却下理由を確認する'],
    '却下のまま保存しても、ToDo は増えない');

Database.rollback(beforeTest);
System.debug('すべて正解です');
```

前の担当者のとおりに作ると、2つめの確認で `Expected: 1, Actual: 2` になって止まる。直したあとで `すべて正解です` が出れば正解。

## ヒント
<details>
<summary>ヒント1（どこが原因か）</summary>

「フローを実行するタイミング」の2つの選択肢を見比べる。
「**…満たすたび**」は、保存したときに条件に当てはまっていれば、**毎回**動く。却下のまま保存すると、また当てはまる。
</details>

<details>
<summary>ヒント2（直し方）</summary>

開始の要素を開き、「フローを実行するタイミング」を「**条件の要件を満たすようにレコードが更新されたときのみ**」に変えて、保存 → 有効化する。
有効なフローを編集すると新しいバージョンができるので、**新しいバージョンを有効化**するのを忘れない。
</details>
''',
    'answer': r'''## 直し方
開始の要素 → フローを実行するタイミング：「**条件の要件を満たすようにレコードが更新されたときのみ**」→ 保存（新しいバージョン）→ 有効化

## 解説
### ポイント
フローを実行するタイミングは2つある。

| 選択肢 | 動くとき | 向いている処理 |
|---|---|---|
| レコードが更新され、条件の要件を満たす**たび** | 保存したときに条件に当てはまっていれば、**毎回** | 保存のたびに整えたい値（S5-03 のような判定）|
| 条件の要件を満たすようにレコードが更新された**ときのみ** | 条件に当てはまって**いなかった**レコードが、当てはまる**ようになったとき**だけ | 「〜になったとき」の1回きりの処理（ToDo・メール・通知） |

- **「〜になったとき」の処理は「ときのみ」を選ぶ**。ToDo やメールのように、2回動くと困る処理は特に
- 作成時は、作った時点で条件に当てはまっていれば、どちらの選択肢でも動く
- 有効なフローを編集すると**新しいバージョン**ができる。新しいバージョンを有効化しないと、古いバージョンが動き続ける

### よくある間違い
- 新しいバージョンを有効化せず、「直したのに増える」と悩む
- フローの中に「すでに ToDo があるか」を調べる処理を足して解決しようとする。動くが、開始条件で絞る方がずっと簡単

### 調べ先
- ヘルプ「レコードトリガーフローのエントリ条件」
''',
}

S5_06 = {
    'id': 'S5-06',
    'title': '【総合】申請の状態に合わせた自動処理をまとめて作る',
    'type': 'project', 'skills': ['ADM-FLOW-01', 'ADM-FLOW-02', 'ADM-FLOW-03'], 'difficulty': 3, 'minutes': 45, 'environment': 'org',
    'goal': [1, 2, 3, 4],
    'focus': 'Lv5 で一番大事な「保存前か保存後か → 開始条件 → 分岐と処理」の順に、要件からフローを組み立てる',
    'question': r'''## 問題
経理部から、承認されたあとの処理について2つ頼まれた。要件を読んで、フローを作る・直すこと。
どのフローに作るか（新しく作るか、今あるフローに足すか）も、自分で決めてよい。

1. 申請が「承認済み」**になったとき**、申請の「承認日」に今日の日付を入れてほしい
2. 承認された申請が**10万円以上**なら、発注の ToDo に加えて、「**固定資産台帳に登録する**」の ToDo も作ってほしい（パソコンなどは会社の資産として登録が要るため）

## 使う名前
| 何を作るか | 表示ラベル | API 参照名 | 種類 |
|---|---|---|---|
| 項目（購入申請） | 承認日 | `ApprovedDate__c` | 日付 |

フローを新しく作るときの表示ラベル・API 参照名は自分で決める。

## 要件
| 状況 | 承認日 | 発注の ToDo（S5-04） | 固定資産の ToDo |
|---|---|---|---|
| 15万円の申請が承認済みになる | 今日 | 1件 | 1件（件名 `固定資産台帳に登録する`、関連先はその申請、割り当て先は申請の所有者） |
| 3万円の申請が承認済みになる | 今日 | 1件 | 作らない |
| 承認済みのまま、品名を直して保存する | 変わらない | 増えない | 増えない |
| 申請中のまま保存する | 空のまま | 作らない | 作らない |

## 確認方法
```apex
Savepoint beforeTest = Database.setSavepoint();

PurchaseRequest__c expensive = new PurchaseRequest__c(ItemName__c = 'ノートパソコン', Amount__c = 150000,
    NeededBy__c = Date.today().addDays(7), Status__c = '申請中');
PurchaseRequest__c cheap = new PurchaseRequest__c(ItemName__c = 'キーボード', Amount__c = 30000,
    NeededBy__c = Date.today().addDays(7), Status__c = '申請中');
insert new List<PurchaseRequest__c>{ expensive, cheap };

Set<Id> requestIds = new Set<Id>{ expensive.Id, cheap.Id };
Assert.areEqual(0, [SELECT COUNT() FROM Task WHERE WhatId IN :requestIds], '申請中では ToDo を作らない');
Assert.isNull([SELECT ApprovedDate__c FROM PurchaseRequest__c WHERE Id = :expensive.Id].ApprovedDate__c, '申請中は承認日が空');

expensive.Status__c = '承認済み';
cheap.Status__c = '承認済み';
update new List<PurchaseRequest__c>{ expensive, cheap };

for (PurchaseRequest__c saved : [SELECT ApprovedDate__c FROM PurchaseRequest__c WHERE Id IN :requestIds]) {
    Assert.areEqual(Date.today(), saved.ApprovedDate__c, '承認済みになったら承認日が今日');
}
Assert.areEqual(1, [SELECT COUNT() FROM Task WHERE WhatId = :expensive.Id AND Subject = '固定資産台帳に登録する'], '15万円は固定資産の ToDo を作る');
Assert.areEqual(0, [SELECT COUNT() FROM Task WHERE WhatId = :cheap.Id AND Subject = '固定資産台帳に登録する'], '3万円は固定資産の ToDo を作らない');
Assert.areEqual(2, [SELECT COUNT() FROM Task WHERE WhatId = :expensive.Id], '15万円の ToDo は2件（発注と固定資産）');
Assert.areEqual(1, [SELECT COUNT() FROM Task WHERE WhatId = :cheap.Id], '3万円の ToDo は1件（発注）');

// 承認済みのまま品名を直す
expensive.ItemName__c = 'ノートパソコン（14インチ）';
update expensive;
Assert.areEqual(2, [SELECT COUNT() FROM Task WHERE WhatId = :expensive.Id], '承認済みのまま保存しても ToDo は増えない');
Assert.areEqual(Date.today(), [SELECT ApprovedDate__c FROM PurchaseRequest__c WHERE Id = :expensive.Id].ApprovedDate__c, '承認日は変わらない');

Database.rollback(beforeTest);
System.debug('すべて正解です');
```

## ヒント
<details>
<summary>ヒント1（どこに作るか）</summary>

要件ごとに「変えるのは申請自身か、別のレコードか」を考える（S5-01）。
- 承認日 → 申請自身 → **保存前**。開始条件は「承認済み」で、「〜になったときのみ」
- 固定資産の ToDo → 別のレコード → **保存後**。開始条件は S5-04 と同じなので、S5-04 のフローに足せる
</details>

<details>
<summary>ヒント2（S5-04 のフローに足すとき）</summary>

発注の ToDo を作ったあとに「決定」要素を置き、`{!$Record.Amount__c}` 次の値以上 `100000` の道でだけ、もう1つ「レコードを作成」を置く。
編集したら、新しいバージョンを有効化する。
</details>
''',
    'answer': r'''## 作り方の例
### 1. 承認日（新しい保存前のフロー）
- 日付項目「承認日」`ApprovedDate__c` を作る
- 新規レコードトリガーフロー（例：「購入申請 承認日の設定」`PurchaseRequest_SetApprovedDate`）
  - 購入申請、作成または更新、条件 `Status__c` ＝ `承認済み`、タイミング「条件の要件を満たすようにレコードが更新されたときのみ」、**高速項目更新**
  - 割り当て：`{!$Record.ApprovedDate__c}` ＝ `{!$Flow.CurrentDate}`
- 有効化

### 2. 固定資産の ToDo（S5-04 のフローに足す）
- `PurchaseRequest_CreateOrderTask` を開く
- 発注の ToDo の「レコードを作成」のあとに「決定」：結果「10万円以上」＝ `{!$Record.Amount__c}` 次の値以上 `100000`
- 「10万円以上」の道に「レコードを作成」：ToDo、Subject `固定資産台帳に登録する`、WhatId `{!$Record.Id}`、OwnerId `{!$Record.OwnerId}`
- デフォルトの結果（10万円未満）の道には何も置かない
- 保存 → **新しいバージョンを有効化**

## 解説
### ポイント
- **要件ごとに「保存前か保存後か」を先に決める**。同じ「承認済みになったとき」の処理でも、申請自身を変える承認日は保存前、ToDo は保存後になる
- **開始条件が同じ処理は、同じフローにまとめられる**。固定資産の ToDo は S5-04 と同じ「承認済みになったときのみ」なので、決定要素を足すだけで済む。フローが増えすぎると、どれがいつ動くかを追いにくくなる
- 「〜になったとき」の処理なので、**どちらのフローも「ときのみ」**。承認済みのまま保存しても、承認日も ToDo も変わらない（S5-05）

### よくある間違い
- 承認日を保存後のフローで「レコードを更新」して入れる（動くが遅い。S5-01）
- 承認日のフローを「満たすたび」にして、承認済みの申請を直すたびに承認日が今日に上書きされる
- S5-04 のフローを編集したあと、新しいバージョンを有効化し忘れる

### 調べ先
- ヘルプ「レコードトリガーフローのベストプラクティス」
- Trailhead「Record-Triggered Flows」
''',
}

PROBLEMS = [S5_01, S5_02, S5_03, S5_04, S5_05, S5_06]
for _p in PROBLEMS:
    for _k, _v in COMMON.items():
        _p.setdefault(_k, _v)
