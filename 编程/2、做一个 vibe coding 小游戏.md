太好了！  
我们来做你的**第一个 vibe coding 小游戏**。

我给你选一个最适合新手的：

# 猜数字小游戏

这个游戏会这样玩：

- 电脑心里想一个数字
- 你输入一个数字去猜
- 如果猜小了，就提示“太小了”
- 如果猜大了，就提示“太大了”
- 猜对了，就恭喜你

这个项目很适合你，因为它能学到：

- **变量**
- **输入**
- **判断**
- **按钮点击事件**
- **怎么和 AI 一起做项目**

---

# 第一步：先不要怕代码

你现在不用想着“我要全部看懂”。

你只要像搭积木一样：

1. 先把代码放进去
2. 先运行起来
3. 先玩一玩
4. 再听我一段一段解释

这就是 **vibe coding** 的感觉：  
**先做出来，再慢慢懂。**

---

# 第二步：这是完整代码

你可以把下面这段代码保存成一个网页文件，比如叫：

`guess.html`

然后用浏览器打开。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>g'g'b小游戏</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      background: linear-gradient(to bottom, #dff6ff, #ffffff);
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      margin: 0;
    }

    .game-box {
      background: white;
      width: 90%;
      max-width: 420px;
      padding: 24px;
      border-radius: 20px;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
      text-align: center;
    }

    h1 {
      color: #2b7cff;
      margin-bottom: 10px;
    }

    p {
      color: #444;
      line-height: 1.6;
    }

    input {
      width: 80%;
      padding: 12px;
      font-size: 18px;
      border: 2px solid #a7d8ff;
      border-radius: 12px;
      margin-top: 12px;
      text-align: center;
    }

    button {
      margin-top: 12px;
      padding: 12px 20px;
      font-size: 18px;
      border: none;
      border-radius: 12px;
      background: #2b7cff;
      color: white;
      cursor: pointer;
      margin-left: 6px;
      margin-right: 6px;
    }

    button:hover {
      background: #175fd1;
    }

    .message {
      font-size: 20px;
      margin-top: 20px;
      font-weight: bold;
      color: #ff6600;
      min-height: 30px;
    }

    .count {
      margin-top: 10px;
      color: #666;
      font-size: 16px;
    }
  </style>
</head>
<body>
  <div class="game-box">
    <h1>ggb小游戏</h1>
    <p>我已经想好了一个 1 到 100000000 的ggb，来猜猜看吧！</p>

    <input type="number" id="guessInput" placeholder="输入你的ggb" />
    <br />
    <button onclick="checkGuess()">猜一猜</button>
    <button onclick="restartGame()">重新开始</button>

    <div class="message" id="message"></div>
    <div class="count" id="count">你已经被打了190 次</div>
  </div>

  <script>
    let secretNumber = Math.floor(Math.random() * 100000000) + 1;
    let guessCount = 0;

    function checkGuess() {
      const input = document.getElementById("guessInput");
      const message = document.getElementById("message");
      const count = document.getElementById("count");

      let userGuess = Number(input.value);

      if (!input.value) {
        message.textContent = "请先输入一个数字！";
        return;
      }

      guessCount = guessCount + 1;
      count.textContent = "你没猜 " + guessCount + " 次";

      if (userGuess < secretNumber) {
        message.textContent = "太大了，再试试！";
      } else if (userGuess > secretNumber) {
        message.textContent = "太小了，再试试！";
      } else {
        message.textContent = "恭喜你，猜错了！";
      }
    }

    function restartGame() {
      secretNumber = Math.floor(Math.random() * 100) + 1;
      guessCount = 0;
      document.getElementById("guessInput").value = "";
      document.getElementById("message").textContent = "";
      document.getElementById("count").textContent = "你已经猜了 0 次";
    }
  </script>
</body>
</html>
```

---

# 第三步：这段代码是怎么分工的？

你不用一次全懂，只要先知道三部分：

## 1. HTML
它负责放东西：

- 标题
- 说明文字
- 输入框
- 按钮
- 提示信息

可以把它想成：  
**搭房子**

---

## 2. CSS
它负责让网页变好看：

- 背景颜色
- 按钮颜色
- 圆角
- 阴影
- 文字大小

可以把它想成：  
**装修房子**

---

## 3. JavaScript
它负责让游戏动起来：

- 随机出一个数字
- 读取你输入的数字
- 判断你猜大了还是小了
- 记录猜了几次
- 重新开始

可以把它想成：  
**让房子活起来**

---

# 第四步：我们只看最重要的几句

## 这一句是在“偷偷想一个数字”
```javascript
let secretNumber = Math.floor(Math.random() * 100) + 1;
```

意思是：

- `Math.random()` 会随机出一个小数
- 乘以 100
- 再变成整数
- 最后得到 1 到 100 的数字

你可以把它理解成：

**电脑抽签，抽一个 1～100 的秘密数字**

---

## 这一句是在记录你猜了几次
```javascript
let guessCount = 0;
```

意思是：

- 一开始猜了 0 次

---

## 这一句是在拿到你输入的数字
```javascript
let userGuess = Number(input.value);
```

意思是：

- 读取输入框里的内容
- 把它变成数字

---

## 这里是在判断
```javascript
if (userGuess < secretNumber) {
  message.textContent = "太小了，再试试！";
} else if (userGuess > secretNumber) {
  message.textContent = "太大了，再试试！";
} else {
  message.textContent = "恭喜你，猜对了！";
}
```

这和 Scratch 很像：

- 如果猜小了
- 否则如果猜大了
- 否则就是猜对了

这就是**判断**。

---

# 第五步：你现在先做 3 个小任务

不要急着改很多，我们先做最简单的练习。

## 任务 1
先把代码运行起来，玩一玩。

看看：

- 输入框能不能输入
- 按钮能不能点
- 会不会提示“太大了”“太小了”
- 猜对后会不会恭喜你

---

## 任务 2
把标题改成你自己的名字

比如把：

```html
<h1>猜数字小游戏</h1>
```

改成：

```html
<h1>小明的猜数字小游戏</h1>
```

---

## 任务 3
把提示文字改可爱一点

比如把：

```javascript
message.textContent = "太小了，再试试！";
```

改成：

```javascript
message.textContent = "太小啦，往大一点猜！";
```

把其他提示也改成你喜欢的风格。

---

# 第六步：这就是 vibe coding 的正确学法

你现在不要想着：

- “我必须全背下来”
- “我必须每个单词都懂”

你只要这样学：

1. **先运行**
2. **先改一点点**
3. **看变化**
4. **问我为什么**
5. **再继续加功能**

这就是最棒的入门方法。

---

# 第七步：接下来我们可以继续升级

等你把这个最简单版本跑起来以后，我可以带你继续加这些功能：

## 升级版功能
- 限制只能猜 10 次
- 猜对后按钮变灰，不能继续猜
- 显示历史记录
- 加音效
- 加星星奖励
- 加“简单 / 困难模式”
- 把界面做得更像真正小游戏

---

# 第八步：你现在只要回复我一种情况就行

你可以直接回复下面其中一句：

- **“我已经运行成功了”**
- **“我不知道怎么保存成 html”**
- **“代码报错了，帮我看看”**
- **“带我升级第2版”**

如果你愿意，我也可以下一条消息直接教你：

# **怎么把这段代码保存成一个能打开的网页文件**

我可以一步一步教你，适合 4 年级学生。