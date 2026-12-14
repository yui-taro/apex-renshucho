# Lv1 ユーザーと権限の基本 の問題

COMMON = {'level': 1, 'language': 'ja', 'source': 'original', 'memo_ids': [], 'learned_ids': []}

S1_00 = {
    'id': 'S1-00',
    'title': '練習用の組織と「購入申請」オブジェクトを用意する',
    'type': 'setup', 'skills': [], 'difficulty': 1, 'minutes': 30, 'environment': 'org',
    'goal': [],
    'focus': 'この練習帳のすべての問題で使う、練習用のオブジェクト「購入申請」を作る',
    'question': r'''## やること
この練習帳では、社内の「備品の購入申請」を題材にする。
Lv1〜Lv8 のすべての問題で、ここで作る **購入申請** オブジェクトを使う。

### 1. 練習用の組織を用意する
- Trailhead Playground か Developer Edition を1つ用意する。Trailhead のチャレンジに使う組織とは**別に**しておくと、チャレンジの採点に影響しない
- 組織の言語が英語なら、右上の自分のアイコン → 設定 → 言語とタイムゾーン で「日本語」にすると、この練習帳の画面名と同じになる

### 2. 「購入申請」オブジェクトを作る
設定 → **オブジェクトマネージャ** → 作成 → **カスタムオブジェクト**

## 使う名前
表示ラベルと API 参照名は、このとおりにする（確認コードがこの名前を使う）。それ以外の設定は自由。

| 何を作るか | 表示ラベル | API 参照名 | 種類 |
|---|---|---|---|
| オブジェクト | 購入申請 | `PurchaseRequest__c` | カスタムオブジェクト |
| レコード名 | 申請番号 | `Name` | 自動採番（表示形式 `PR-{0000}`、開始番号 1） |
| 項目 | 品名 | `ItemName__c` | テキスト（80）、必須 |
| 項目 | 金額 | `Amount__c` | 通貨（16, 0） |
| 項目 | 部署 | `Department__c` | 選択リスト：営業部 / 経理部 / 開発部 |
| 項目 | 状態 | `Status__c` | 選択リスト：下書き / 申請中 / 承認済み / 却下 / 取り下げ / 期限切れ（デフォルト：下書き） |
| 項目 | 購入希望日 | `NeededBy__c` | 日付 |

## 要件
- オブジェクトを作るときに、**「レポートを許可」「活動を許可」** にチェックを入れる（Lv4 のレポートと Lv5 の ToDo で使う）
- **タブ**を作る（オブジェクト作成画面の「新規カスタムタブを起動」にチェック）
- 選択リストの値は、表示ラベルと API 参照名を同じにする（値を入力すると、自動で同じになる）
- 項目を作るときの「項目レベルセキュリティ」の画面は、そのまま（すべてのプロファイルで参照可能）でよい

## 確認方法
開発者コンソールの匿名実行で、次のコードを動かす。レコードを1件作って確かめ、最後に元に戻すので、組織にデータは残らない。

```apex
Savepoint beforeTest = Database.setSavepoint();

PurchaseRequest__c request = new PurchaseRequest__c(
    ItemName__c = 'ノートパソコン',
    Amount__c = 150000,
    Department__c = '営業部',
    NeededBy__c = Date.today().addDays(14)
);
insert request;

request = [SELECT Name, Status__c FROM PurchaseRequest__c WHERE Id = :request.Id];
Assert.isTrue(request.Name.startsWith('PR-'), '申請番号は PR- で始まる自動採番');
Assert.areEqual('下書き', request.Status__c, '状態の初期値は「下書き」');

Database.rollback(beforeTest);
System.debug('すべて正解です');
```

エラーが出ず、デバッグログに `すべて正解です` が出れば準備完了。

- `Invalid type: PurchaseRequest__c`：オブジェクトの API 参照名が違う
- `Variable does not exist` や `No such column`：項目の API 参照名が違う
- `bad value for restricted picklist field`：選択リストの値の書き方が違う（「営業部」の前後に空白がないかなど）
''',
    'answer': r'''## 手順の例
1. 設定 → オブジェクトマネージャ → 作成 → カスタムオブジェクト
2. 表示ラベル「購入申請」、オブジェクト名「PurchaseRequest」（API 参照名は自動で `PurchaseRequest__c` になる）
3. レコード名「申請番号」、データ型「自動採番」、表示形式 `PR-{0000}`、開始番号 `1`
4. 「レポートを許可」「活動を許可」「新規カスタムタブを起動」にチェックして保存。タブのスタイルを選ぶ
5. 「項目とリレーション」→ 新規 で、表の項目を1つずつ作る
   - 状態：値を1行に1つずつ入力し、「最初の値をデフォルトとして使用」にチェックすると「下書き」がデフォルトになる

## 解説
### ポイント
- **API 参照名は、あとから変えると影響が大きい**。フロー・レポート・確認コード・Apex が API 参照名で項目を指すため。現場でも、最初に名前を決めてから作る
- 表示ラベルは日本語、API 参照名は英語にするのが一般的。英語の API 参照名なら、Apex やデータローダーの CSV でも扱いやすい
- 「活動を許可」は、あとからでもオブジェクトの編集で付けられる

### 調べ先
- ヘルプ「カスタムオブジェクトの作成」「カスタム項目の作成」
''',
}

S1_01 = {
    'id': 'S1-01',
    'title': 'このユーザーは何ができる？を予想する（プロファイル＋権限セット）',
    'type': 'predict', 'skills': ['ADM-PERM-01'], 'difficulty': 1, 'minutes': 15, 'environment': 'none',
    'goal': [1],
    'focus': '「プロファイルは1人1つの土台、権限セットは足し算」で、ユーザーができることを読み取る',
    'question': r'''## 問題
次の①〜⑥のユーザーは、「購入申請」で **できる** か **できない** かを答えなさい。
理由も1行で書くこと。

先に、Salesforce の権限の決まりを1つだけ覚えておく。

- **プロファイル**：ユーザー1人に**必ず1つだけ**付く。権限の土台
- **権限セット**：1人に**いくつでも**付けられる。プロファイルに権限を**足す**
- 権限セットグループ：権限セットを束ねたもの。中身の権限セットを全部付けたのと同じ

| | プロファイルで付いている権限 | 権限セット（グループ）で付いている権限 | 質問 |
|---|---|---|---|
| ① | 購入申請：参照 | なし | 新しい申請を**作成**できる？ |
| ② | 購入申請：参照 | 購入申請：参照・作成 | 新しい申請を**作成**できる？ |
| ③ | 購入申請：参照・作成・編集 | 購入申請：参照だけ | 申請を**編集**できる？ |
| ④ | 購入申請：参照・作成・編集。項目「金額」：参照だけ | 項目「金額」：参照・編集 | 申請の**金額を書き換え**られる？ |
| ⑤ | 購入申請：権限なし | 項目「金額」：参照・編集 | 申請の**金額を見られる**？ |
| ⑥ | 購入申請：参照 | グループ「経理担当」＝ 権限セットA（購入申請：作成）＋ 権限セットB（購入申請：編集） | 申請を**作成**できる？ **編集**できる？ |

## 確認方法
紙に答えを書いてから、解答と照らし合わせる。①〜⑥がすべて合っていれば正解。
''',
    'answer': r'''## 答え
| | 答え | 理由 |
|---|---|---|
| ① | **できない** | どこにも「作成」が付いていない |
| ② | **できる** | 権限セットが「作成」を**足す** |
| ③ | **できる** | 権限セットは足すだけで、**減らせない**。プロファイルの「編集」が残る |
| ④ | **できる** | 項目権限も足し算。権限セットが「金額」の「編集」を足す |
| ⑤ | **できない** | 項目権限があっても、**オブジェクトの参照権限がない**と、レコードそのものを開けない |
| ⑥ | **作成も編集もできる** | グループは、中身の権限セットを全部付けたのと同じ |

## 解説
### ポイント
- **権限は「どれか1つで付いていれば、できる」**（足し算）。プロファイルと権限セットのどこかで付いていればよい
- **権限セットで権限を取り上げることはできない**。減らしたいときは、プロファイルか、権限を付けている権限セットの方を直す
- **オブジェクト権限が先、項目権限はその次**。オブジェクトを参照できない人に、項目の権限だけ付けても意味がない
- だから現場では、**プロファイルは最小限**にして、職務ごとの権限は**権限セット（グループ）で足す**形が勧められている。プロファイルを人数分コピーしなくて済み、「誰に何を足したか」もわかりやすい

### よくある間違い
- ③を「権限セットが参照だけなので、編集できない」と答える（権限セットで減らせると思っている）
- ⑤を「項目に権限があるから見られる」と答える

### 調べ先
- ヘルプ「権限セット」「プロファイル」
- Trailhead「User Management」の「Control Access to Objects」あたり
''',
}

S1_02 = {
    'id': 'S1-02',
    'title': 'プロファイルをコピーして、オブジェクト権限と項目権限を決める',
    'type': 'build', 'skills': ['ADM-PERM-02'], 'difficulty': 1, 'minutes': 20, 'environment': 'org',
    'goal': [3],
    'focus': 'プロファイルで「オブジェクトに何ができるか」と「項目を見られるか・書けるか」を決める',
    'question': r'''## 問題
購入申請を使う一般の社員向けに、プロファイルを1つ作りなさい。
一般の社員は、申請を作って直すことはできるが、**削除はできない**。また、金額は**見えるが書き換えられない**（金額は経理が入れる）。

標準のプロファイルは権限を変えられないので、**コピーして**作る。

## 使う名前
| 何を作るか | 名前 | 種類 |
|---|---|---|
| プロファイル | 購入申請 一般 | 「標準 Platform ユーザー」（英語の組織では Standard Platform User）をコピーする |

## 要件
- **購入申請**（オブジェクト）：参照・作成・編集ができる。**削除はできない**
- 項目 **金額**：参照できるが、**編集できない**
- 項目 **部署・状態・購入希望日**：参照も編集もできる
- 購入申請の**タブ**：「デフォルトで表示」

ライセンスが「Salesforce Platform」のプロファイルをコピーするのは、練習用の組織では Salesforce のフルライセンスがほとんど残っていないため。Platform ライセンスでも、カスタムオブジェクトは使える。ライセンスの残りは、設定 → **会社情報** の「ユーザーライセンス」で見られる。

## 確認方法
匿名実行で、次のコードを動かす。プロファイルの権限は、裏では「プロファイル専用の権限セット」として保存されているので、それを読んで確かめる。

```apex
Profile profile = [SELECT Id FROM Profile WHERE Name = '購入申請 一般'];
PermissionSet profilePermission = [
    SELECT Id FROM PermissionSet
    WHERE ProfileId = :profile.Id AND IsOwnedByProfile = true
];

ObjectPermissions objectPermission = [
    SELECT PermissionsRead, PermissionsCreate, PermissionsEdit, PermissionsDelete
    FROM ObjectPermissions
    WHERE ParentId = :profilePermission.Id AND SobjectType = 'PurchaseRequest__c'
];
Assert.isTrue(objectPermission.PermissionsRead, '参照できる');
Assert.isTrue(objectPermission.PermissionsCreate, '作成できる');
Assert.isTrue(objectPermission.PermissionsEdit, '編集できる');
Assert.isFalse(objectPermission.PermissionsDelete, '削除はできない');

FieldPermissions amountPermission = [
    SELECT PermissionsRead, PermissionsEdit
    FROM FieldPermissions
    WHERE ParentId = :profilePermission.Id AND Field = 'PurchaseRequest__c.Amount__c'
];
Assert.isTrue(amountPermission.PermissionsRead, '金額は参照できる');
Assert.isFalse(amountPermission.PermissionsEdit, '金額は編集できない');

FieldPermissions statusPermission = [
    SELECT PermissionsEdit
    FROM FieldPermissions
    WHERE ParentId = :profilePermission.Id AND Field = 'PurchaseRequest__c.Status__c'
];
Assert.isTrue(statusPermission.PermissionsEdit, '状態は編集できる');

System.debug('すべて正解です');
```

- `List has no rows for assignment to SObject`：その行に当たる設定がない。プロファイル名が違うか、オブジェクト・項目に**権限が1つも付いていない**（権限が何もないと、行そのものが作られない）

## ヒント
<details>
<summary>ヒント1（コピー）</summary>

設定 → ユーザー → **プロファイル** → 「標準 Platform ユーザー」の行の「コピー」。新しいプロファイル名を入れて保存する。
</details>

<details>
<summary>ヒント2（どこで設定するか）</summary>

作ったプロファイルの画面で、**オブジェクト設定** → 購入申請 → 編集。
ここで「オブジェクト権限」と「項目権限」と「タブの設定」を一度に変えられる。
画面の形が違う（旧画面）ときは、プロファイルの「編集」→「カスタムオブジェクト権限」と、オブジェクトマネージャの各項目の「項目レベルセキュリティを設定」で変える。
</details>
''',
    'answer': r'''## 手順の例
1. 設定 → ユーザー → プロファイル → 「標準 Platform ユーザー」の「コピー」
2. プロファイル名「購入申請 一般」で保存
3. オブジェクト設定 → 購入申請 → 編集
   - タブの設定：デフォルトで表示
   - オブジェクト権限：参照・作成・編集にチェック。削除・すべて表示・すべて変更は外す
   - 項目権限：金額は「参照アクセス権」だけ。部署・状態・購入希望日は「参照アクセス権」と「編集アクセス権」
4. 保存

## 解説
### ポイント
- **標準プロファイルは権限を変えられない**。コピーしてカスタムプロファイルを作る
- プロファイルで決めるのは、**オブジェクト権限**（参照・作成・編集・削除）と**項目権限**（参照・編集）。項目権限のことを「**項目レベルセキュリティ**（FLS）」とも呼ぶ
- 「編集」にチェックを入れると「参照」も自動で付く。編集するには見えないといけないから
- 必須項目（品名）は、項目権限を外せない。必須なのに書けないと保存できないから
- 「すべて表示」「すべて変更」は、共有の設定を無視して全レコードを見る・変える強い権限。一般の社員には付けない（Lv2 で詳しく扱う）

### よくある間違い
- 標準プロファイル「標準 Platform ユーザー」をそのまま直そうとして、チェックボックスが押せない
- オブジェクト権限だけ設定して、**項目権限を見落とす**。金額が編集できてしまう

### 調べ先
- ヘルプ「プロファイルでのオブジェクト権限と項目権限の設定」
- ヘルプ「項目レベルセキュリティ」
''',
}

S1_03 = {
    'id': 'S1-03',
    'title': 'ユーザーを作り、そのユーザーとしてログインして確かめる',
    'type': 'build', 'skills': ['ADM-USER-01'], 'difficulty': 1, 'minutes': 20, 'environment': 'org',
    'goal': [2],
    'focus': 'ユーザーを作り、「そのユーザーとしてログイン」で、本人に見えている画面を確かめる',
    'question': r'''## 問題
営業部に、新しく **山田 花子** さんが入った。
山田さんのユーザーを作り、S1-02 のプロファイル「購入申請 一般」を割り当てなさい。
作ったら、**山田さんとしてログイン**して、要件どおりに使えるかを画面で確かめる。

## 使う名前
| 何を作るか | 値 |
|---|---|
| 姓 / 名 | 山田 / 花子 |
| 別名 | `hyamada` |
| ユーザーライセンス | Salesforce Platform |
| プロファイル | 購入申請 一般 |

ユーザー名とメールは自分で決める。

- **ユーザー名**はメールアドレスの形で、**世界中の Salesforce で重複しない**ものにする（例：`hyamada.自分の名前の英字@example.com`）。実在のアドレスでなくてよい
- **メール**には自分のメールアドレスを入れる。パスワード設定のメールが届く

## 要件
- 有効なユーザーにする
- ロールは空のままでよい（Lv2 で設定する）

## 確認方法
### 1. 確認コード
匿名実行で、次のコードを動かす。

```apex
User user = [
    SELECT IsActive, Profile.Name, Profile.UserLicense.Name
    FROM User WHERE Alias = 'hyamada'
];
Assert.isTrue(user.IsActive, '有効なユーザー');
Assert.areEqual('購入申請 一般', user.Profile.Name, 'プロファイル');
Assert.areEqual('Salesforce Platform', user.Profile.UserLicense.Name, 'ライセンス');
System.debug('すべて正解です');
```

### 2. 山田さんとしてログインして確かめる
設定 → ユーザー → 山田 花子 の詳細画面 → **ログイン** ボタン。山田さんとして次の4つを確かめる。

| 確かめること | 期待する結果 |
|---|---|
| アプリランチャー（左上の9つの点）で「購入申請」を探す | タブが開ける |
| 新規で申請を1件作る（品名・部署・購入希望日を入力） | 保存できる |
| 作った申請の編集画面で「金額」を見る | 入力できない（表示だけ） |
| 申請の右上のメニューを見る | 「削除」がない |

確かめたら、右上の自分のアイコン → **ログアウト** で管理者に戻る。

確認コードで `すべて正解です` が出て、画面の4つが期待どおりなら正解。

## ヒント
<details>
<summary>ヒント1（「ログイン」ボタンがない）</summary>

管理者が他のユーザーとしてログインするには、組織の設定が要る。
設定 → クイック検索「**ログインアクセスポリシー**」→「管理者は任意のユーザーとしてログインできる」にチェックして保存する。
</details>

<details>
<summary>ヒント2（ライセンスが選べない）</summary>

ユーザーライセンスを先に「Salesforce Platform」にすると、プロファイルの選択肢がそのライセンスのものに絞られる。
「購入申請 一般」は「標準 Platform ユーザー」をコピーしたので、Salesforce Platform ライセンス用のプロファイルになっている。
</details>
''',
    'answer': r'''## 手順の例
1. 設定 → ユーザー → **ユーザー** → 新規ユーザー
2. 姓「山田」、名「花子」、別名 `hyamada`、メール（自分のアドレス）、ユーザー名（重複しないもの）
3. ユーザーライセンス「Salesforce Platform」、プロファイル「購入申請 一般」
4. 「有効」にチェックがあることを確かめて保存
5. 設定 → クイック検索「ログインアクセスポリシー」→「管理者は任意のユーザーとしてログインできる」にチェック（まだなら）
6. 山田さんのユーザー詳細 → ログイン → 確認方法の4つを確かめる → ログアウト

## 解説
### ポイント
- **ユーザーには、ライセンスとプロファイルが必ず1つずつ付く**。ライセンスは「使える機能の上限」、プロファイルは「その中で何を許すか」
- **「そのユーザーとしてログイン」は、権限の設定を確かめる一番確実な方法**。管理者の画面では全部見えてしまうので、設定が効いているかはわからない
- ユーザーは**削除できない**。辞めた人は「無効」にする（ライセンスが空く）。レコードの所有者や履歴が残るため

### よくある間違い
- ユーザー名を `hyamada@example.com` のようにして「すでに使われています」と出る。ユーザー名は、世界中の Salesforce 組織で重複できない
- 管理者の画面で「金額が編集できる」と確かめて、正しく設定できていないと勘違いする

### 調べ先
- ヘルプ「ユーザーの追加」「他のユーザーとしてログイン」
''',
}

S1_04 = {
    'id': 'S1-04',
    'title': '権限セットで、1人だけに「金額」の編集を足す',
    'type': 'build', 'skills': ['ADM-PERM-03'], 'difficulty': 1, 'minutes': 20, 'environment': 'org',
    'goal': [3],
    'focus': 'プロファイルを変えずに、権限セットで特定の人だけに権限を足す',
    'question': r'''## 問題
山田さんが、しばらく経理の手伝いをすることになった。山田さん**だけ**、申請の「金額」を入力できるようにしたい。

プロファイル「購入申請 一般」を直すと、同じプロファイルの全員が金額を書けてしまう。
そこで、**権限セット**を作って山田さんに割り当てる。

## 使う名前
| 何を作るか | 表示ラベル | API 参照名 |
|---|---|---|
| 権限セット | 購入申請 金額編集 | `PurchaseRequestAmountEdit` |

## 要件
- 権限セットで、購入申請の項目 **金額** を「参照・編集」できるようにする
- 権限セットのライセンスは「**--なし--**」にする（どのライセンスのユーザーにも割り当てられるようにする）
- 山田 花子 さんに割り当てる
- プロファイル「購入申請 一般」は**変えない**

## 確認方法
### 1. 確認コード
```apex
PermissionSet amountEdit = [SELECT Id FROM PermissionSet WHERE Name = 'PurchaseRequestAmountEdit'];
FieldPermissions amountPermission = [
    SELECT PermissionsRead, PermissionsEdit
    FROM FieldPermissions
    WHERE ParentId = :amountEdit.Id AND Field = 'PurchaseRequest__c.Amount__c'
];
Assert.isTrue(amountPermission.PermissionsEdit, '権限セットで、金額を編集できる');

User yamada = [SELECT Id FROM User WHERE Alias = 'hyamada'];
Integer assignmentCount = [
    SELECT COUNT() FROM PermissionSetAssignment
    WHERE AssigneeId = :yamada.Id AND PermissionSetId = :amountEdit.Id
];
Assert.areEqual(1, assignmentCount, '山田さんに割り当てた');

Profile profile = [SELECT Id FROM Profile WHERE Name = '購入申請 一般'];
FieldPermissions profileAmount = [
    SELECT PermissionsEdit FROM FieldPermissions
    WHERE Parent.ProfileId = :profile.Id AND Field = 'PurchaseRequest__c.Amount__c'
];
Assert.isFalse(profileAmount.PermissionsEdit, 'プロファイルは変えていない');

System.debug('すべて正解です');
```

### 2. 山田さんとしてログインして確かめる
| 確かめること | 期待する結果 |
|---|---|
| S1-03 で作った申請の編集画面で「金額」を見る | **入力できる** |

確認コードで `すべて正解です` が出て、山田さんが金額を入力できれば正解。

## ヒント
<details>
<summary>ヒント1（作る場所）</summary>

設定 → ユーザー → **権限セット** → 新規。作ったら「オブジェクト設定」→ 購入申請 → 編集 で、項目権限を変える。
</details>

<details>
<summary>ヒント2（割り当て）</summary>

権限セットの画面の「割り当ての管理」→「割り当てを追加」で山田さんを選ぶ。
ユーザーの詳細画面の「権限セットの割り当て」からでも割り当てられる。
</details>
''',
    'answer': r'''## 手順の例
1. 設定 → ユーザー → 権限セット → 新規
2. 表示ラベル「購入申請 金額編集」、API 参照名 `PurchaseRequestAmountEdit`、ライセンス「--なし--」で保存
3. オブジェクト設定 → 購入申請 → 編集 → 項目権限で「金額」の参照・編集にチェック → 保存
   - オブジェクト権限は付けなくてよい。山田さんはプロファイルで購入申請を参照・編集できる（足し算）
4. 割り当ての管理 → 割り当てを追加 → 山田 花子 → 割り当て

## 解説
### ポイント
- **「この人だけ」の権限は、権限セットで足す**。プロファイルを直すと、同じプロファイルの全員に効いてしまう
- 権限セットは**足すだけ**。今回のように、プロファイルで「参照だけ」の項目に、権限セットで「編集」を足せる（S1-01 の④）
- ライセンス「--なし--」の権限セットは、どのライセンスのユーザーにも割り当てられる。特定のライセンスを選ぶと、そのライセンスのユーザーにしか割り当てられない
- 手伝いが終わったら、**権限セットの割り当てを外す**だけで元に戻る。プロファイルを触らないので安全

### よくある間違い
- プロファイル「購入申請 一般」の金額を編集可能にしてしまう（全員が書けるようになる）
- 権限セットを作っただけで、山田さんに**割り当てるのを忘れる**

### 調べ先
- ヘルプ「権限セットの作成」「権限セットの割り当て」
''',
}

S1_05 = {
    'id': 'S1-05',
    'title': '権限セットグループで「経理担当」の権限をまとめる',
    'type': 'build', 'skills': ['ADM-PERM-04'], 'difficulty': 2, 'minutes': 25, 'environment': 'org',
    'goal': [4],
    'focus': '職務に必要な権限セットを、権限セットグループで1つにまとめて渡す',
    'question': r'''## 問題
経理の人には、「金額の編集」に加えて「**全部の申請を見る**」権限も必要だとわかった。
経理の人が増えるたびに権限セットを1つずつ割り当てるのは手間で、付け忘れも起きる。

そこで、経理に必要な権限セットを**権限セットグループ「経理担当」**にまとめ、山田さんにはグループを割り当てる。

## 使う名前
| 何を作るか | 表示ラベル | API 参照名 |
|---|---|---|
| 権限セット（新しく作る） | 購入申請 全件参照 | `PurchaseRequestViewAll` |
| 権限セットグループ | 経理担当 | `AccountingStaff` |

## 要件
- 権限セット「購入申請 全件参照」：購入申請の**参照**と**すべて表示**ができる（ライセンスは「--なし--」）
- 権限セットグループ「経理担当」に、次の2つの権限セットを入れる
  - 購入申請 金額編集（S1-04）
  - 購入申請 全件参照
- 山田さんには、**グループ「経理担当」を割り当てる**。S1-04 で直接割り当てた「購入申請 金額編集」は**外す**（グループの中に入っているので、二重になる）

## 確認方法
### 1. 確認コード
```apex
PermissionSetGroup accountingGroup = [
    SELECT Id, Status FROM PermissionSetGroup WHERE DeveloperName = 'AccountingStaff'
];
Assert.areEqual('Updated', accountingGroup.Status, 'グループの権限が計算し終わっている');

Set<String> componentNames = new Set<String>();
for (PermissionSetGroupComponent component : [
    SELECT PermissionSet.Name FROM PermissionSetGroupComponent
    WHERE PermissionSetGroupId = :accountingGroup.Id
]) {
    componentNames.add(component.PermissionSet.Name);
}
Assert.isTrue(componentNames.contains('PurchaseRequestAmountEdit'), 'グループに金額編集が入っている');
Assert.isTrue(componentNames.contains('PurchaseRequestViewAll'), 'グループに全件参照が入っている');

PermissionSet viewAll = [SELECT Id FROM PermissionSet WHERE Name = 'PurchaseRequestViewAll'];
ObjectPermissions viewAllPermission = [
    SELECT PermissionsRead, PermissionsViewAllRecords FROM ObjectPermissions
    WHERE ParentId = :viewAll.Id AND SobjectType = 'PurchaseRequest__c'
];
Assert.isTrue(viewAllPermission.PermissionsViewAllRecords, '全件参照に「すべて表示」が付いている');

User yamada = [SELECT Id FROM User WHERE Alias = 'hyamada'];
Integer groupCount = [
    SELECT COUNT() FROM PermissionSetAssignment
    WHERE AssigneeId = :yamada.Id AND PermissionSetGroupId = :accountingGroup.Id
];
Assert.areEqual(1, groupCount, '山田さんにグループを割り当てた');

Integer directCount = [
    SELECT COUNT() FROM PermissionSetAssignment
    WHERE AssigneeId = :yamada.Id AND PermissionSet.Name = 'PurchaseRequestAmountEdit'
];
Assert.areEqual(0, directCount, '金額編集の直接の割り当ては外した');

System.debug('すべて正解です');
```

- `Updating` で止まるとき：グループの権限を計算中。少し待ってから、もう一度動かす

### 2. 山田さんとしてログインして確かめる
| 確かめること | 期待する結果 |
|---|---|
| S1-03 で作った申請の編集画面で「金額」を見る | 今も入力できる（グループの中の金額編集が効いている） |

## ヒント
<details>
<summary>ヒント1（作る場所）</summary>

設定 → ユーザー → **権限セットグループ** → 新規。作ったら「グループ内の権限セット」→「権限セットを追加」。
</details>

<details>
<summary>ヒント2（「すべて表示」）</summary>

権限セットのオブジェクト設定で、購入申請の「すべて表示」にチェックする。「すべて表示」を付けると「参照」も自動で付く。
</details>
''',
    'answer': r'''## 手順の例
1. 設定 → 権限セット → 新規：「購入申請 全件参照」`PurchaseRequestViewAll`、ライセンス「--なし--」
2. オブジェクト設定 → 購入申請 → 編集 → 「参照」「すべて表示」にチェック → 保存
3. 設定 → 権限セットグループ → 新規：「経理担当」`AccountingStaff`
4. グループ内の権限セット → 権限セットを追加 →「購入申請 金額編集」「購入申請 全件参照」→ 追加
5. グループの「割り当ての管理」→ 山田 花子 を追加
6. 山田さんのユーザー詳細 →「権限セットの割り当て」で「購入申請 金額編集」を削除（外す）

## 解説
### ポイント
- **権限セットは「機能ごと」に小さく作り、グループで「職務ごと」にまとめる**。新しい経理の人には、グループを1つ割り当てるだけで済む
- 職務の権限が増えたら、**グループに権限セットを1つ足す**だけで、経理担当の全員に効く
- グループは、中の権限セットを合わせた権限を計算してから効く。その間の状態が `Updating`、終わると `Updated`（画面では「更新済み」）
- 「**すべて表示**」は、共有の設定に関係なく**全レコードを見られる**強い権限。経理のように本当に全件が必要な職務だけに付ける（Lv2 の共有とのちがいを、そこで扱う）

### よくある間違い
- グループを作っただけで、山田さんへの割り当てを忘れる
- 直接割り当てた権限セットを外し忘れる。動きは変わらないが、あとで「グループを外したのに、まだ金額を書ける」という混乱のもとになる

### 調べ先
- ヘルプ「権限セットグループ」
''',
}

S1_06 = {
    'id': 'S1-06',
    'title': '【総合】営業部と経理部の新しいメンバーに、必要な権限だけを渡す',
    'type': 'project', 'skills': ['ADM-USER-01', 'ADM-PERM-01', 'ADM-PERM-03', 'ADM-PERM-04'], 'difficulty': 2, 'minutes': 40, 'environment': 'org',
    'goal': [1, 2, 3, 4],
    'focus': 'Lv1 で一番大事な「プロファイルは土台、職務の権限は権限セット（グループ）で足す」を、要件から自分で組み立てる',
    'question': r'''## 問題
4月の人事異動で、次のようになった。要件どおりに使えるように、ユーザーと権限を設定しなさい。

- 山田 花子 さんは、経理の手伝いが終わり、**営業部の一般の社員**に戻る
- 経理部に **佐藤 健** さんが入った
- 経理部から「経理の人は、**間違った申請を削除**できるようにしてほしい」と頼まれた

## 使う名前
| 何を作るか | 値 |
|---|---|
| ユーザー（姓 / 名） | 佐藤 / 健 |
| 別名 | `ksato` |
| 権限セット（新しく作るなら） | 表示ラベル：購入申請 削除、API 参照名：`PurchaseRequestDelete` |

## 要件
| | 山田 花子（営業部） | 佐藤 健（経理部） |
|---|---|---|
| 申請の作成・編集 | できる | できる |
| 金額の編集 | **できない** | できる |
| 全部の申請を見る（すべて表示） | **できない** | できる |
| 申請の削除 | **できない** | できる |

- 2人とも、ライセンスは Salesforce Platform、プロファイルは「購入申請 一般」
- **プロファイル「購入申請 一般」は変えない**（営業部のほかの人にも使っているため）
- 経理部に人が増えたときに、**1つ割り当てるだけで**佐藤さんと同じ権限になるようにする

## 確認方法
### 1. 確認コード
```apex
User yamada = [SELECT Id, IsActive, Profile.Name FROM User WHERE Alias = 'hyamada'];
User sato = [SELECT Id, IsActive, Profile.Name, Profile.UserLicense.Name FROM User WHERE Alias = 'ksato'];
Assert.isTrue(sato.IsActive, '佐藤さんは有効');
Assert.areEqual('購入申請 一般', sato.Profile.Name, '佐藤さんのプロファイル');
Assert.areEqual('Salesforce Platform', sato.Profile.UserLicense.Name, '佐藤さんのライセンス');
Assert.areEqual('購入申請 一般', yamada.Profile.Name, '山田さんのプロファイル');

PermissionSetGroup accountingGroup = [SELECT Id, Status FROM PermissionSetGroup WHERE DeveloperName = 'AccountingStaff'];
Assert.areEqual('Updated', accountingGroup.Status, 'グループの権限が計算し終わっている');

// 山田さんには、経理のグループも購入申請の権限セットも付いていない
Integer yamadaExtra = [
    SELECT COUNT() FROM PermissionSetAssignment
    WHERE AssigneeId = :yamada.Id
    AND (PermissionSetGroupId = :accountingGroup.Id OR PermissionSet.Name LIKE 'PurchaseRequest%')
];
Assert.areEqual(0, yamadaExtra, '山田さんには経理の権限を付けない');

// 佐藤さんにはグループ「経理担当」が付いている
Integer satoGroup = [
    SELECT COUNT() FROM PermissionSetAssignment
    WHERE AssigneeId = :sato.Id AND PermissionSetGroupId = :accountingGroup.Id
];
Assert.areEqual(1, satoGroup, '佐藤さんにグループ「経理担当」を割り当てた');

// グループ「経理担当」で、削除まで含めた経理の権限がそろっている
Set<Id> groupPermissionSetIds = new Set<Id>();
for (PermissionSetGroupComponent component : [
    SELECT PermissionSetId FROM PermissionSetGroupComponent WHERE PermissionSetGroupId = :accountingGroup.Id
]) {
    groupPermissionSetIds.add(component.PermissionSetId);
}
Boolean canDelete = false;
Boolean canViewAll = false;
for (ObjectPermissions permission : [
    SELECT PermissionsDelete, PermissionsViewAllRecords FROM ObjectPermissions
    WHERE ParentId IN :groupPermissionSetIds AND SobjectType = 'PurchaseRequest__c'
]) {
    canDelete = canDelete || permission.PermissionsDelete;
    canViewAll = canViewAll || permission.PermissionsViewAllRecords;
}
Assert.isTrue(canDelete, 'グループで、申請を削除できる');
Assert.isTrue(canViewAll, 'グループで、すべての申請を見られる');

Boolean canEditAmount = false;
for (FieldPermissions permission : [
    SELECT PermissionsEdit FROM FieldPermissions
    WHERE ParentId IN :groupPermissionSetIds AND Field = 'PurchaseRequest__c.Amount__c'
]) {
    canEditAmount = canEditAmount || permission.PermissionsEdit;
}
Assert.isTrue(canEditAmount, 'グループで、金額を編集できる');

// プロファイルでは削除できない
Profile profile = [SELECT Id FROM Profile WHERE Name = '購入申請 一般'];
ObjectPermissions profileObject = [
    SELECT PermissionsDelete FROM ObjectPermissions
    WHERE Parent.ProfileId = :profile.Id AND SobjectType = 'PurchaseRequest__c'
];
Assert.isFalse(profileObject.PermissionsDelete, 'プロファイルは変えていない');

System.debug('すべて正解です');
```

### 2. 2人としてログインして確かめる
| ユーザー | 確かめること | 期待する結果 |
|---|---|---|
| 山田さん | 申請の編集画面の「金額」 | 入力できない |
| 山田さん | 申請の右上のメニュー | 「削除」がない |
| 佐藤さん | 山田さんが作った申請を開く | 開ける（すべて表示） |
| 佐藤さん | 申請の右上のメニュー | 「削除」がある（押さなくてよい） |

確認コードで `すべて正解です` が出て、画面の4つが期待どおりなら正解。

## ヒント
<details>
<summary>ヒント1（削除の権限をどこに付けるか）</summary>

プロファイル「購入申請 一般」に付けると、営業部の人も削除できてしまう。
経理だけの権限は、権限セットを作って**グループ「経理担当」に足す**。そうすれば、グループを割り当てた全員に効く。
</details>

<details>
<summary>ヒント2（削除にチェックが付かない）</summary>

「削除」には「参照」と「編集」が必要。チェックを入れると、参照と編集も自動で付く。
</details>
''',
    'answer': r'''## 手順の例
1. **権限セット「購入申請 削除」**（`PurchaseRequestDelete`、ライセンス「--なし--」）を作り、購入申請の「削除」にチェック（参照・編集も自動で付く）
2. **権限セットグループ「経理担当」**に「購入申請 削除」を追加する。状態が「更新済み」になるまで待つ
3. **佐藤さん**を作る：姓「佐藤」名「健」、別名 `ksato`、ライセンス Salesforce Platform、プロファイル「購入申請 一般」
4. 佐藤さんに**グループ「経理担当」**を割り当てる
5. **山田さん**のユーザー詳細 →「権限セットグループの割り当て」から「経理担当」を外す
6. 確認コードを動かし、2人としてログインして画面を確かめる

## 解説
### ポイント
- **職務の権限は、権限セットを足したグループで渡す**。経理部に人が増えても、グループを1つ割り当てるだけ。経理の権限が増えたら、グループに権限セットを1つ足すだけ
- **人が職務を離れたら、グループを外すだけ**で元に戻る（山田さん）。プロファイルを変えないので、ほかの人に影響しない
- **プロファイルは「全員に共通の土台」だけにする**。「購入申請 一般」に削除を付けると、営業部の全員が削除できてしまう（S1-01 の③：権限セットでは減らせない）
- 設計の順番は「**全員に共通のもの → プロファイル**」「**職務ごとのもの → 権限セット → グループ**」

### よくある間違い
- 「削除」をプロファイルに付ける（営業部も削除できてしまう）
- 「削除」の権限セットを佐藤さんに**直接**割り当てる。今は動くが、経理部に人が増えたときに付け忘れる
- 山田さんのグループを外し忘れる。山田さんが今も金額を書ける

### 調べ先
- ヘルプ「権限セットグループ」「ユーザー権限とアクセス」
- Trailhead「User Management」
''',
}

PROBLEMS = [S1_00, S1_01, S1_02, S1_03, S1_04, S1_05, S1_06]
for _p in PROBLEMS:
    for _k, _v in COMMON.items():
        _p.setdefault(_k, _v)
