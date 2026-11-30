import pyxel

class App:
    def __init__(self):
        pyxel.init(160, 120, title="Walk Animation")
        pyxel.load("my_resource.pyxres")  # Pyxel Editorで作成した画像を読み込み
        self.x = 70
        self.y = 60
        self.frame = 2      # アニメーションの現在フレーム
        self.direction = 1 
        self.enemies = []
        self.spawn_interval = 60
        self.attack_timer = 0   # 攻撃エフェクトの残り表示フレーム数
        self.attack_frame = 0   # 3枚のエフェクトのうち何枚目か（0, 1, 2）
        self.attack_power = 1  # 1回の攻撃で与えるダメージ（HP2の敵なら2回で撃破
        self.hit_enemy_ids = []  # 1回の攻撃中にすでにヒットした敵のID
        self.next_enemy_id = 1   # 敵に振る固有IDの連番
        self.defeated_count = 0  # 倒した敵の数
        self.game_over = False  # Trueになったらゲームオーバー
        self.started = False  # Falseの間はスタート画面、Trueになったらゲーム開始
        self.cleared = False  # 討伐数100でTrue（ゲームクリア）
        self.gameover_sound_played = False  # ゲームオーバー音の再生済みフラグ
        pyxel.run(self.update, self.draw)
    def update_attack_power(self):
    # 20体倒すごとに適用される攻撃力の段階
        power_levels = [1, 2, 3, 5]
        stage = self.defeated_count // 20
        if stage >= len(power_levels):
            self.attack_power = power_levels[-1]
        else:
            self.attack_power = power_levels[stage]    
    def update(self):
        if not self.started:
            if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_A):
                self.started = True
                pyxel.playm(1, loop=True)  # 音楽0番をループ再生
            return
            return
        # ゲームオーバー中は更新を止める（Rキーで再開できるようにする場合の例）
        if self.game_over:
            if pyxel.btnp(pyxel.KEY_R) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_A):
                self.game_over = False
                self.enemies = []
                self.defeated_count = 0
                self.x = 60
                self.y = 60
                self.gameover_sound_played = False
                pyxel.stop()
                pyxel.playm(1, loop=True)  # 通常BGMを再開する場合
            return
        # クリア済みのときは更新を止める（Rキーで再開したい場合の例）
        if self.cleared:
            if pyxel.btnp(pyxel.KEY_R) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_A):
                self.cleared = False
                self.game_over = False
                self.enemies = []
                self.defeated_count = 0
                self.attack_power = 1
                self.x = 60
                self.y = 60
            return
        # 移動処理
        if pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_RIGHT):
            self.x += 2
            self.direction = 1
            self.frame = (pyxel.frame_count // 6) % 2  # フレームを切り替え
        elif pyxel.btn(pyxel.KEY_LEFT) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_LEFT):
            self.x -= 2
            self.direction = -1
            self.frame = (pyxel.frame_count // 6) % 2
        elif pyxel.btn(pyxel.KEY_UP) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_UP):
            self.y -= 2
            self.frame = (pyxel.frame_count // 6) % 2
        elif pyxel.btn(pyxel.KEY_DOWN) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_DOWN):
            self.y += 2
            self.frame = (pyxel.frame_count // 6) % 2
        else:
            self.frame = 2  # 立ちポーズ
            
        if pyxel.frame_count % self.spawn_interval == 0 and len(self.enemies) < 10:
            side = pyxel.rndi(0, 3)  # 0:上, 1:下, 2:左, 3:右
            if side == 0:  # 画面の上の外
                x = pyxel.rndi(-16, 160)
                y = -16
            elif side == 1:  # 画面の下の外
                x = pyxel.rndi(-16, 160)
                y = 120
            elif side == 2:  # 画面の左の外
                x = -16
                y = pyxel.rndi(-16, 120)
            else:  # 画面の右の外
                x = 160
                y = pyxel.rndi(-16, 120)

            enemy = {"id": self.next_enemy_id,"x": x, "y": y, "hp":5}
            self.next_enemy_id += 1
            self.enemies.append(enemy)
            
        if pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_A) and self.attack_timer == 0:
            self.attack_timer = 12
            self.attack_frame = 0
            self.hit_enemy_ids = []  # 新しい攻撃が始まったのでヒット履歴をクリア

        # 敵を少しずつ自機（self.x, self.y）に近づける
        speed = 0.5  # 移動速度（大きくすると速くなる）
        for enemy in self.enemies:
            if enemy["x"] < self.x:
                enemy["x"] += speed
            elif enemy["x"] > self.x:
                enemy["x"] -= speed

            if enemy["y"] < self.y+4:
                enemy["y"] += speed
            elif enemy["y"] > self.y-4:
                enemy["y"] -= speed
            
            # 「自機の半径」と敵の当たり判定（敵半径4pxを足す場合は 1 + 4 = 5 -> 25）
                # 自機中心から1px以内を厳密に狙う場合は hit_radius = 1 にしてください
            player_cx = self.x + 8
            player_cy = self.y + 8
            enemy_cx = enemy["x"] + 4
            enemy_cy = enemy["y"] + 4

            dx = enemy_cx - player_cx
            dy = enemy_cy - player_cy
            dist_sq = dx * dx + dy * dy
            
            hit_radius = 5
            if dist_sq <= hit_radius * hit_radius:
                self.game_over = True
                if not self.gameover_sound_played:
                    pyxel.stop()               # 再生中のBGMを止める
                    pyxel.playm(2, loop=False) # MUSIC 2 を一度だけ再生
                    self.gameover_sound_played = True
                break    
        # スペースキーを押したら攻撃開始（例: 3枚 × 4フレーム = 計12フレーム表示）
        if pyxel.btnp(pyxel.KEY_SPACE) and self.attack_timer == 0:
            self.attack_timer = 12
            self.attack_frame = 0
            self.hit_enemy_ids = []

        # 攻撃中のフレーム進行と3枚切り替え
        if self.attack_timer > 0:
            self.attack_timer -= 1
            # 残り時間から 0 -> 1 -> 2 の3枚に順番に切り替える
            elapsed = 12 - self.attack_timer
            self.attack_frame = min(2, elapsed // 4)
        # 攻撃中（self.attack_timer > 0）なら、自機の中心から半径8ピクセル以内の敵を消す
        if self.attack_timer > 0:
            player_cx = self.x + 8
            player_cy = self.y + 8
            attack_radius = 16

            for enemy in self.enemies:
                if enemy["id"] in self.hit_enemy_ids:
                    continue
                # 敵のサイズが 8x8 の場合の中心座標（16x16 の場合は + 8 に変更）
                enemy_cx = enemy["x"] + 4
                enemy_cy = enemy["y"] + 4

                dx = enemy_cx - player_cx
                dy = enemy_cy - player_cy
                distance_sq = dx * dx + dy * dy
                

                if distance_sq <= attack_radius * attack_radius:
                    # 半径8ピクセル以内に入ったので消す（リストに残さない）
                    enemy["hp"] -= self.attack_power
                    self.hit_enemy_ids.append(enemy["id"])
                    # HPが0以下になった敵の数を数えて加算
                    defeated_now = sum(1 for enemy in self.enemies if enemy["hp"] <= 0)
                    self.defeated_count += defeated_now
                    self.update_attack_power()
                    self.enemies = [enemy for enemy in self.enemies if enemy["hp"] > 0]

                    # HPが0より大きい敵だけ残す
                    self.enemies = [enemy for enemy in self.enemies if enemy["hp"] > 0]
                    # HPが0以下になった敵をリストから削除して残す敵だけにする
                    self.enemies = [enemy for enemy in self.enemies if enemy["hp"] > 0]
                    if self.defeated_count >= 100:
                       self.cleared = True
    def draw(self):
        pyxel.cls(0)
        pyxel.bltm(0, 0, 0, 0, 0, 160, 120)
        for enemy in self.enemies:
            pyxel.blt(enemy["x"], enemy["y"], 0, 0, 40, 8, 8, 0)
        # 攻撃エフェクト（3枚）の描画
        if self.attack_timer > 0:
        
            # 自機の右向きなら右前（）、左向きなら左前）に出す例
            eff_x = self.x -8  
            eff_y = self.y -8

            # 3枚が横に並んでいる場合の例: (32 + self.attack_frame * 16, 16)
            # Resタブで3枚の左上の座標を確認して u, v を合わせてください
            u = 16 + self.attack_frame * 32
            v = 48
            pyxel.blt(eff_x, eff_y, 0, u, v, self.direction * 32, 32, 0)
            
        # 自機の中心（16x16想定）から半径8ピクセルの攻撃範囲を円で表示
        cx = self.x + 8
        cy = self.y + 8
        pyxel.circb(cx, cy, 14, 10)  # 10番（黄色）で円を描画
        # 向きによって描画を反転（wの符号で反転）
        pyxel.blt(self.x, self.y, 0, self.frame * 16, 0, 16 * self.direction, 16, 0)
        # 敵の頭上に現在HPを表示（デバッグ用）
        for enemy in self.enemies:
            pyxel.text(enemy["x"], enemy["y"] - 8, str(enemy["hp"]), 7)
        # 画面左上に倒した敵の数を表示
        pyxel.text(4, 4, f"DEFEATED: {self.defeated_count}", 7)
        if not self.started:
            pyxel.cls(0)  # 背景を黒にする場合（お好みで変更可）
            pyxel.text(35, 48, "VAMPIRE'S JOURNEY DEMO", 7)
            pyxel.text(40, 68, "PRESS SPACE OR ENTER", 10)
            return
        if self.game_over:
            pyxel.cls(0) 
            pyxel.text(65, 56, "GAME OVER", 8)
            pyxel.text(50, 68, "PRESS R TO RETRY", 2)
        if self.cleared:
            pyxel.cls(0)
            pyxel.text(52, 56, "STAGE CLEAR!", 10)
            pyxel.text(44, 68, "DEFEATED: 100", 7)
            pyxel.text(42, 80, "PRESS R TO RETRY", 6)
App()
