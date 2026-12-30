// --- 1. Active Nodes 随机数字变化 ---
        function updateActiveNodes() {
            const activeNodesElement = document.getElementById('activeNodes');
            let currentNodes = 156847; // 初始值

            // 切换语言后立即按新语言重新格式化
            document.addEventListener('i18n:changed', () => {
                activeNodesElement.textContent = I18n.number(currentNodes);
            });
            
            function generateRandomNodes() {
                // 每次变化幅度在当前值的-5%到+5%之间
                const changePercent = (Math.random() - 0.5) * 0.1; // -0.05 到 0.05
                const change = Math.floor(currentNodes * changePercent);
                
                // 更新当前值
                currentNodes += change;
                
                // 确保数值在8万到30万范围内
                currentNodes = Math.max(80000, Math.min(300000, currentNodes));
                
                // 格式化数字，添加千位分隔符（跟随当前语言）
                activeNodesElement.textContent = I18n.number(currentNodes);
                
                // 设置下次更新时间（1-9秒随机）
                const nextUpdateTime = 1000 + Math.random() * 8000; // 1-9秒
                setTimeout(generateRandomNodes, nextUpdateTime);
            }
            
            // 开始更新
            generateRandomNodes();
        }
        
        // 启动Active Nodes更新
        updateActiveNodes();

        // --- 2. NEURAL SYNC 随机数字变化 ---
        function updateNeuralSync() {
            const neuralSyncElement = document.getElementById('neuralSync');
            let currentValue = 0.0012; // 初始值
            
            function generateRandomValue() {
                // 随机选择增加或减少
                const isIncrease = Math.random() > 0.5;
                
                // 在0.0002-0.0008范围内随机取一个变化值
                const changeAmount = 0.0002 + Math.random() * 0.0006; // 0.0002到0.0008
                
                // 应用变化
                if (isIncrease) {
                    currentValue += changeAmount;
                } else {
                    currentValue -= changeAmount;
                }
                
                // 确保数值在0.0009-0.01范围内
                currentValue = Math.max(0.0009, Math.min(0.01, currentValue));
                
                // 格式化数字，保留4位小数
                const formattedValue = currentValue.toFixed(4);
                neuralSyncElement.innerHTML = `${formattedValue}<small style="font-size: 10px;">ms</small>`;
                
                // 设置下次更新时间（3-9秒随机）
                const nextUpdateTime = 3000 + Math.random() * 6000; // 3-9秒
                setTimeout(generateRandomValue, nextUpdateTime);
            }
            
            // 开始更新
            generateRandomValue();
        }
        
        // 启动NEURAL SYNC更新
        updateNeuralSync();

        // --- 3. ENERGY YIELD 随机数字变化 ---
        function updateEnergyYield() {
            const energyYieldElement = document.getElementById('energyYield');
            let currentValue = 94.8; // 初始值
            
            function generateRandomValue() {
                // 随机选择增加或减少
                const isIncrease = Math.random() > 0.5;
                
                // 在0.2-2.3范围内随机取一个变化值
                const changeAmount = 0.2 + Math.random() * 2.1; // 0.2到2.3
                
                // 应用变化
                if (isIncrease) {
                    currentValue += changeAmount;
                } else {
                    currentValue -= changeAmount;
                }
                
                // 确保数值在合理范围内（50.0到150.0）
                currentValue = Math.max(50.0, Math.min(150.0, currentValue));
                
                // 格式化数字，保留1位小数
                const formattedValue = currentValue.toFixed(1);
                energyYieldElement.innerHTML = `${formattedValue}<small style="font-size: 10px;">GW/s</small>`;
                
                // 设置下次更新时间（4-13秒随机）
                const nextUpdateTime = 4000 + Math.random() * 9000; // 4-13秒
                setTimeout(generateRandomValue, nextUpdateTime);
            }
            
            // 开始更新
            generateRandomValue();
        }
        
        // 启动ENERGY YIELD更新
        updateEnergyYield();

        // --- 2.5. 星星般的小蓝点与球体融合效果 ---
        function createStarDotsSystem() {
            const container = document.getElementById('floating-dots');
            const animations = ['starFloat1', 'starFloat2', 'starFloat3'];
            let activeDots = [];
            let globe3D = null; // 3D球体引用
            let lastAttractionTime = 0; // 上次吸引时间
            let nextAttractionDelay = 2000 + Math.random() * 3000; // 2-5秒的初始延迟
            
            function createDot() {
                const dot = document.createElement('div');
                dot.className = 'floating-dot';
                
                // 在球体范围外生成点
                let startX, startY;
                const sphereCenterX = window.innerWidth / 2;
                const sphereCenterY = window.innerHeight / 2;
                const sphereRadius = 250; // 球体显示半径 + 安全边距
                
                do {
                    startX = Math.random() * (window.innerWidth - 50) + 25;
                    startY = Math.random() * (window.innerHeight - 50) + 25;
                    
                    // 计算到球心的距离
                    const distanceToCenter = Math.sqrt(
                        Math.pow(startX - sphereCenterX, 2) + 
                        Math.pow(startY - sphereCenterY, 2)
                    );
                    
                    // 如果距离大于球体半径，则位置有效
                    if (distanceToCenter > sphereRadius) {
                        break;
                    }
                } while (true);
                
                dot.style.left = startX + 'px';
                dot.style.top = startY + 'px';
                
                // 随机星星动画
                const animationType = animations[Math.floor(Math.random() * animations.length)];
                const duration = 6 + Math.random() * 4; // 从8-14秒改为6-10秒，运动更快
                
                dot.style.animation = `${animationType} ${duration}s linear infinite`;
                container.appendChild(dot);
                activeDots.push(dot);
                
                // 降低被球体吸引的概率，并且增加延迟
                const willBeAttracted = Math.random() < 0.25; // 降低到25%
                if (willBeAttracted) {
                    const attractTime = 5 + Math.random() * 10; // 5-15秒后开始吸引
                    setTimeout(() => {
                        attractToSphere(dot);
                    }, attractTime * 1000);
                } else {
                    // 60秒后自然消失（如果没被吸引）
                    setTimeout(() => {
                        if (dot.parentNode && !dot.classList.contains('attracted')) {
                            removeDot(dot);
                        }
                    }, 60000);
                }
            }
            
            function attractToSphere(dot) {
                if (!dot.parentNode || dot.classList.contains('attracted')) return;
                
                // 检查是否到了可以吸引的时间
                const currentTime = Date.now();
                if (currentTime - lastAttractionTime < nextAttractionDelay) {
                    return; // 还没到时间，不执行吸引
                }
                
                // 更新时间记录
                lastAttractionTime = currentTime;
                nextAttractionDelay = 2000 + Math.random() * 3000; // 设置下次2-5秒的延迟
                
                dot.classList.add('attracted');
                dot.style.animation = 'none';
                
                // 获取当前位置
                const rect = dot.getBoundingClientRect();
                const currentX = rect.left + rect.width / 2;
                const currentY = rect.top + rect.height / 2;
                
                // 球体中心
                const sphereCenterX = window.innerWidth / 2;
                const sphereCenterY = window.innerHeight / 2;
                
                // 计算球体表面位置
                const angle = Math.random() * Math.PI * 2;
                const sphereRadius = 200;
                const targetX = sphereCenterX + Math.cos(angle) * sphereRadius;
                const targetY = sphereCenterY + Math.sin(angle) * sphereRadius;
                
                // 设置吸引动画
                dot.style.position = 'fixed';
                dot.style.left = currentX + 'px';
                dot.style.top = currentY + 'px';
                dot.style.transition = 'all 2.5s cubic-bezier(0.25, 0.46, 0.45, 0.94)';
                dot.style.zIndex = '15';
                
                // 开始吸引
                requestAnimationFrame(() => {
                    dot.style.left = targetX + 'px';
                    dot.style.top = targetY + 'px';
                    dot.style.transform = 'scale(0.8)';
                });
                
                // 吸附到球体
                setTimeout(() => {
                    if (dot.parentNode && dot.classList.contains('attracted')) {
                        // 立即停止所有过渡和动画
                        dot.style.transition = 'none';
                        dot.style.animation = 'none';
                        
                        // 将点添加到3D球体系统中，并变成球的颜色
                        dot.classList.add('attached');
                        addDotToSphere(dot, targetX, targetY);
                        
                        // 不再设置移除定时器，点永久保留在球上
                    }
                }, 2500);
            }
            
            function removeDotFromSphere(dot) {
                // 这个函数现在只用于清理，附着的点不再主动移除
                attachedDots = attachedDots.filter(dotData => dotData.element !== dot);
                
                if (dot.parentNode) {
                    dot.parentNode.removeChild(dot);
                }
            }
            
            function removeDot(dot) {
                if (dot.parentNode) {
                    dot.parentNode.removeChild(dot);
                    activeDots = activeDots.filter(d => d !== dot);
                }
            }
            
            // 持续生成星星点，但控制吸引频率
            setInterval(createDot, 500); // 从600ms改为500ms，生成更频繁
            
            // 初始生成适量的点
            for(let i = 0; i < 25; i++) { // 从20个增加到25个
                setTimeout(createDot, i * 150); // 从200ms改为150ms，生成更快
            }
        }
        
        // 启动星星点系统
        createStarDotsSystem();

        // --- 3. 增强版 3D 神经网络 ---
        let scene, camera, renderer, globe, points, attachedDots = [];
        let pulsingRegions = []; // 存储正在闪烁的区域
        let sphereSegments = []; // 存储球体网格片段
        
        // 球体旋转速度控制
        let baseRotationSpeedY = 0.002;
        let baseRotationSpeedX = 0.001;
        let currentSpeedMultiplier = 1;
        let targetSpeedMultiplier = 1;
        let speedTransitionProgress = 0;
        let nextSpeedChangeTime = Date.now() + 3000 + Math.random() * 5000; // 3-8秒后第一次变速

        function init() {
            scene = new THREE.Scene();
            camera = new THREE.PerspectiveCamera(75, window.innerWidth/window.innerHeight, 0.1, 2000);
            camera.position.z = 900;

            renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
            renderer.setSize(window.innerWidth, window.innerHeight);
            document.getElementById('canvas-container').appendChild(renderer.domElement);

            // 创建球体网络
            const geometry = new THREE.SphereGeometry(400, 40, 40);
            const wireMaterial = new THREE.MeshBasicMaterial({
                color: 0x4A90E2,
                wireframe: true,
                transparent: true,
                opacity: 0.1
            });
            globe = new THREE.Mesh(geometry, wireMaterial);
            scene.add(globe);

            // 增加发光粒子节点
            const pGeometry = new THREE.BufferGeometry();
            const pCount = 1500;
            const pos = [];
            for(let i=0; i<pCount; i++) {
                const r = 400;
                const theta = Math.random() * Math.PI * 2;
                const phi = Math.acos(2 * Math.random() - 1);
                pos.push(r*Math.sin(phi)*Math.cos(theta), r*Math.sin(phi)*Math.sin(theta), r*Math.cos(phi));
            }
            pGeometry.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
            const pMaterial = new THREE.PointsMaterial({ size: 2, color: 0x4A90E2, transparent: true, opacity: 0.8 });
            points = new THREE.Points(pGeometry, pMaterial);
            globe.add(points);

            // 添加环境装饰点
            const starGeo = new THREE.BufferGeometry();
            const starPos = [];
            for(let i=0; i<3000; i++) starPos.push((Math.random()-0.5)*2000, (Math.random()-0.5)*2000, (Math.random()-0.5)*2000);
            starGeo.setAttribute('position', new THREE.Float32BufferAttribute(starPos, 3));
            const starMat = new THREE.PointsMaterial({ size: 1, color: 0xffffff, transparent: true, opacity: 0.3 });
            const stars = new THREE.Points(starGeo, starMat);
            scene.add(stars);
            
            // 存储星星引用用于动画
            window.backgroundStars = stars;
            
            // 启动随机区域闪烁系统
            startRandomPulsing();
        }
        
        function startRandomPulsing() {
            function createPulsingRegion() {
                if (attachedDots.length < 3) return; // 至少需要3个附着点才能形成区域
                
                // 随机选择一个中心点
                const centerDot = attachedDots[Math.floor(Math.random() * attachedDots.length)];
                if (!centerDot.element || !centerDot.element.parentNode) return;
                
                // 找到附近的点（基于3D距离）
                const nearbyDots = attachedDots.filter(dot => {
                    if (!dot.element || !dot.element.parentNode || dot === centerDot) return false;
                    
                    const distance = centerDot.spherePos.distanceTo(dot.spherePos);
                    return distance < 200; // 距离阈值
                });
                
                // 随机选择2-5个附近的点
                const regionSize = Math.min(nearbyDots.length, Math.floor(Math.random() * 4) + 2);
                const selectedDots = [centerDot];
                
                for (let i = 0; i < regionSize && i < nearbyDots.length; i++) {
                    const randomIndex = Math.floor(Math.random() * nearbyDots.length);
                    const dot = nearbyDots.splice(randomIndex, 1)[0];
                    selectedDots.push(dot);
                }
                
                // 开始闪烁
                const pulsingDuration = 1000 + Math.random() * 7000; // 1-8秒
                const regionId = Date.now() + Math.random();
                
                selectedDots.forEach(dot => {
                    if (dot.element && dot.element.parentNode) {
                        dot.element.classList.add('pulsing');
                        dot.pulsingRegionId = regionId;
                    }
                });
                
                pulsingRegions.push({
                    id: regionId,
                    dots: selectedDots,
                    endTime: Date.now() + pulsingDuration
                });
                
                // 停止闪烁
                setTimeout(() => {
                    selectedDots.forEach(dot => {
                        if (dot.element && dot.element.parentNode && dot.pulsingRegionId === regionId) {
                            dot.element.classList.remove('pulsing');
                            delete dot.pulsingRegionId;
                        }
                    });
                    
                    // 从活跃区域列表中移除
                    pulsingRegions = pulsingRegions.filter(region => region.id !== regionId);
                }, pulsingDuration);
            }
            
            // 每3-8秒创建一个新的闪烁区域
            function scheduleNextPulsing() {
                const nextInterval = 3000 + Math.random() * 5000;
                setTimeout(() => {
                    createPulsingRegion();
                    scheduleNextPulsing();
                }, nextInterval);
            }
            
            scheduleNextPulsing();
        }

        function animate() {
            requestAnimationFrame(animate);
            
            // 处理球体旋转速度变化
            updateRotationSpeed();
            
            // 应用当前速度
            globe.rotation.y += baseRotationSpeedY * currentSpeedMultiplier;
            globe.rotation.x += baseRotationSpeedX * currentSpeedMultiplier;
            
            // 让背景星星缓慢旋转
            if (window.backgroundStars) {
                window.backgroundStars.rotation.y += 0.0002;
                window.backgroundStars.rotation.x += 0.0001;
                window.backgroundStars.rotation.z += 0.0001;
            }
            
            // 更新吸附点的位置，让它们跟随球体旋转
            updateAttachedDots();
            
            renderer.render(scene, camera);
        }
        
        function updateRotationSpeed() {
            const currentTime = Date.now();
            
            // 检查是否到了变速时间
            if (currentTime >= nextSpeedChangeTime) {
                // 设置新的目标速度（1-5倍）
                targetSpeedMultiplier = 1 + Math.random() * 4; // 1-5倍速度
                speedTransitionProgress = 0;
                
                // 设置下次变速时间（当前加速持续2-5秒，然后恢复正常，再等待3-8秒）
                const accelerationDuration = 2000 + Math.random() * 3000; // 2-5秒加速
                const normalDuration = 1000; // 1秒恢复到正常
                const waitDuration = 3000 + Math.random() * 5000; // 3-8秒等待
                
                // 如果当前是正常速度，则加速
                if (Math.abs(currentSpeedMultiplier - 1) < 0.1) {
                    nextSpeedChangeTime = currentTime + accelerationDuration;
                } else {
                    // 如果当前是加速状态，则恢复正常
                    targetSpeedMultiplier = 1;
                    nextSpeedChangeTime = currentTime + normalDuration + waitDuration;
                }
            }
            
            // 平滑过渡到目标速度
            if (Math.abs(currentSpeedMultiplier - targetSpeedMultiplier) > 0.01) {
                const transitionSpeed = 0.02; // 过渡速度
                if (currentSpeedMultiplier < targetSpeedMultiplier) {
                    currentSpeedMultiplier = Math.min(targetSpeedMultiplier, currentSpeedMultiplier + transitionSpeed);
                } else {
                    currentSpeedMultiplier = Math.max(targetSpeedMultiplier, currentSpeedMultiplier - transitionSpeed);
                }
            }
        }
        
        function updateAttachedDots() {
            attachedDots.forEach(dotData => {
                updateSingleDot(dotData);
            });
        }
        
        function addDotToSphere(dotElement, screenX, screenY) {
            // 将屏幕坐标转换为3D球体表面坐标
            const vector = new THREE.Vector3(
                (screenX / window.innerWidth) * 2 - 1,
                -(screenY / window.innerHeight) * 2 + 1,
                0.5
            );
            
            vector.unproject(camera);
            vector.sub(globe.position).normalize();
            vector.multiplyScalar(400); // 球体半径
            
            // 存储点的3D位置信息
            const dotData = {
                element: dotElement,
                spherePos: vector.clone()
            };
            
            attachedDots.push(dotData);
            
            // 停止所有自身动画和过渡效果
            dotElement.style.animation = 'none';
            dotElement.style.transition = 'none';
            dotElement.style.position = 'fixed';
            dotElement.style.zIndex = '5';
            dotElement.classList.add('attached');
            
            // 立即设置为球体表面位置
            updateSingleDot(dotData);
        }
        
        function updateSingleDot(dotData) {
            if (dotData.element && dotData.element.parentNode) {
                // 计算3D球体上的点在屏幕上的位置
                const vector = new THREE.Vector3(
                    dotData.spherePos.x,
                    dotData.spherePos.y,
                    dotData.spherePos.z
                );
                
                // 应用球体的旋转
                vector.applyMatrix4(globe.matrixWorld);
                
                // 转换为屏幕坐标
                vector.project(camera);
                
                const screenX = (vector.x * 0.5 + 0.5) * window.innerWidth;
                const screenY = (-vector.y * 0.5 + 0.5) * window.innerHeight;
                
                // 更新DOM元素位置（无过渡动画）
                dotData.element.style.left = screenX + 'px';
                dotData.element.style.top = screenY + 'px';
                
                // 根据z深度调整透明度，但保持小尺寸
                const depth = (vector.z + 1) / 2; // 0-1范围
                const baseOpacity = 0.6 + depth * 0.4;
                const baseScale = 0.8 + depth * 0.2; // 更小的缩放范围，与球体粒子一致
                
                // 如果不在闪烁状态，应用正常的深度效果
                if (!dotData.element.classList.contains('pulsing')) {
                    dotData.element.style.opacity = baseOpacity;
                    dotData.element.style.transform = `scale(${baseScale})`;
                }
                // 闪烁状态下，深度只影响透明度，缩放由CSS动画控制
                else {
                    dotData.element.style.opacity = baseOpacity * 0.9;
                }
            }
        }

        try {
            if (typeof THREE !== 'undefined') {
                init();
                animate();
            }
        } catch (error) {
            console.warn('[3d] WebGL 初始化失败，已保留文本界面', error);
        }
        window.addEventListener('resize', () => {
            if (!renderer || !camera) return;
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        });

        // --- 登录弹窗功能 ---
        function openLoginModal() {
            document.getElementById('loginModal').classList.add('active');
        }
        
        function closeLoginModal() {
            document.getElementById('loginModal').classList.remove('active');
            clearErrors();
        }
        
        function switchTab(tab) {
            // 切换标签按钮状态
            document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
            const activeBtn = document.querySelector(`.tab-btn[data-tab="${tab}"]`);
            if (activeBtn) activeBtn.classList.add('active');
            
            // 切换表单显示
            document.querySelectorAll('.form-container').forEach(form => form.classList.remove('active'));
            document.getElementById(tab + 'Form').classList.add('active');
            
            // 清除错误信息
            clearErrors();
        }
        
        function clearErrors() {
            document.querySelectorAll('.input-error').forEach(error => error.textContent = '');
            document.querySelectorAll('input, textarea').forEach(input => {
                input.style.borderColor = 'var(--border)';
            });
        }
        
        function validateUsername(username) {
            const regex = /^[a-zA-Z0-9]+$/;
            return regex.test(username);
        }
        
        function showError(inputId, message) {
            const input = document.getElementById(inputId);
            const errorElement = document.querySelector(`#${inputId} + .input-error`);
            if (errorElement) {
                errorElement.textContent = message;
            }
            input.style.borderColor = '#ff4757';
        }
        
        function handleLogin(event) {
            event.preventDefault();
            clearErrors();
            
            const username = document.getElementById('loginUsername').value.trim();
            const password = document.getElementById('loginPassword').value;
            
            // 验证用户名格式
            if (!validateUsername(username)) {
                showError('loginUsername', I18n.t('error.username'));
                return;
            }
            
            // 模拟登录失败（所有账号都登录错误）
            setTimeout(() => {
                showCustomAlert('error', I18n.t('alert.deniedTitle'), I18n.t('alert.deniedMessage'));
            }, 500);
        }
        
        function handleRegister(event) {
            event.preventDefault();
            clearErrors();
            
            const username = document.getElementById('regUsername').value.trim();
            const email = document.getElementById('regEmail').value.trim();
            const password = document.getElementById('regPassword').value;
            const reason = document.getElementById('regReason').value.trim();
            
            // 验证用户名格式
            if (!validateUsername(username)) {
                showError('regUsername', I18n.t('error.username'));
                return;
            }
            
            // 模拟提交成功
            setTimeout(() => {
                showCustomAlert('success', I18n.t('alert.submittedTitle'),
                    I18n.t('alert.submittedMessage', { username: username }));
                closeLoginModal();
                
                // 清空表单
                document.getElementById('registerForm').querySelector('form').reset();
            }, 500);
        }
        
        // 自定义提示弹窗
        function showCustomAlert(type, title, message) {
            const alertOverlay = document.getElementById('customAlert');
            const alertIcon = document.getElementById('alertIcon');
            const alertIconSymbol = document.getElementById('alertIconSymbol');
            const alertTitle = document.getElementById('alertTitle');
            const alertMessage = document.getElementById('alertMessage');
            
            // 设置图标和样式
            alertIcon.className = `alert-icon ${type}`;
            switch(type) {
                case 'error':
                    alertIconSymbol.textContent = '✕';
                    break;
                case 'success':
                    alertIconSymbol.textContent = '✓';
                    break;
                case 'info':
                    alertIconSymbol.textContent = 'i';
                    break;
            }
            
            alertTitle.textContent = title;
            alertMessage.textContent = message;
            
            alertOverlay.classList.add('active');
        }
        
        function closeCustomAlert() {
            document.getElementById('customAlert').classList.remove('active');
        }
        
        // 点击弹窗外部关闭
        document.getElementById('loginModal').addEventListener('click', function(e) {
            if (e.target === this) {
                closeLoginModal();
            }
        });
        
        document.getElementById('customAlert').addEventListener('click', function(e) {
            if (e.target === this) {
                closeCustomAlert();
            }
        });
        
        // ESC键关闭弹窗
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                closeLoginModal();
                closeCustomAlert();
            }
        });
// 暴露给模板内联事件（保持原有调用方式兼容）
window.openLoginModal = openLoginModal;
window.closeLoginModal = closeLoginModal;
window.switchTab = switchTab;
window.handleLogin = handleLogin;
window.handleRegister = handleRegister;
window.closeCustomAlert = closeCustomAlert;

// 事件绑定（替代内联 onclick / onsubmit）
document.querySelectorAll('[data-action="open-login"]').forEach(btn => btn.addEventListener('click', openLoginModal));
document.querySelectorAll('[data-action="close-login"]').forEach(btn => btn.addEventListener('click', closeLoginModal));
document.querySelectorAll('[data-action="close-alert"]').forEach(btn => btn.addEventListener('click', closeCustomAlert));
document.querySelectorAll('.tab-btn[data-tab]').forEach(btn => {
    btn.addEventListener('click', () => switchTab(btn.getAttribute('data-tab')));
});
document.querySelectorAll('form[data-form="login"]').forEach(form => form.addEventListener('submit', handleLogin));
document.querySelectorAll('form[data-form="register"]').forEach(form => form.addEventListener('submit', handleRegister));
