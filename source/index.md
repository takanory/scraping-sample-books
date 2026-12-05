# Scraping Sample Books

Webスクレイピングの練習用に作成したサンプルの書籍サイトです。
書籍一覧ページ(ページング付き)と、書籍ごとの詳細ページで構成されています。

**[書籍一覧を見る](books/page1.md)**

## ページ構成

| ページ | URL | 内容 |
|---|---|---|
| 書籍一覧 | `books/pageN.html` | 発売日の新しい順に21件ずつ表示 |
| 書籍詳細 | `books/detail/<ISBN>.html` | 書籍1冊の詳細情報(ISBNがない書籍は `book-<番号>.html`) |

## 書籍一覧ページ

各書籍はカード形式で表示され、カードから詳細ページにリンクしています。

| class | 内容 |
|---|---|
| `book-card` | 書籍1冊分のカード(詳細ページへのリンク) |
| `book-title` | 書籍タイトル |
| `book-price` | 価格(例: `3,520円`) |
| `book-release-date` | 発売日(例: `2026年3月16日 発売`) |
| `pagination` | ページャ全体 |
| `page-prev` / `page-next` | 前のページ / 次のページへのリンク |
| `page-link` / `page-current` | 他のページへのリンク / 現在のページ番号 |

## 書籍詳細ページ

書籍の情報は定義リスト(`<dl>`)で、項目名が `<dt>`、値が `<dd>` に入っています。

| class | 内容 |
|---|---|
| `book-image` | 書影画像 |
| `book-detail` | 詳細情報全体 |
| `book-author` | 著者 |
| `book-price` | 価格 |
| `book-release-date` | 発売日(例: `2026-03-16`) |
| `book-format` | 判型 |
| `book-pages` | ページ数 |
| `book-isbn` | ISBN |
| `book-url` | 出版社の書籍ページへのリンク |
| `back-to-list` | 書籍一覧へ戻るリンク |

値が存在しない項目は `-` と表示されます。

```{toctree}
:hidden:
:glob:

books/page*
```

