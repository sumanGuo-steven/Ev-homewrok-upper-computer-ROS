"""
串口管理器

负责串口的连接、断开和指令发送。
使用 pyserial 库实现串口通信。
"""

from typing import List, Optional
import struct

import serial
import serial.tools.list_ports

from PySide6.QtCore import QObject, Signal, QTimer


class SerialManager(QObject):
    """
    串口管理器
    
    负责管理串口连接和指令发送，提供以下功能：
    - 获取可用串口列表
    - 连接/断开串口
    - 发送控制指令
    
    Signals:
        connected: 串口连接成功时发出
        disconnected: 串口断开时发出
        error_occurred: 发生错误时发出，携带错误信息
    """
    
    # 信号定义
    connected = Signal()
    disconnected = Signal()
    error_occurred = Signal(str)
    gpio_state_changed = Signal(bool)
    
    # 协议常量
    FRAME_HEADER = bytes([0x54, 0xA5])
    CMD_LIGHT_SWITCH = 0x01
    CMD_LIGHT_BRIGHTNESS = 0x02
    
    # 默认串口配置
    DEFAULT_BAUD_RATE = 115200
    DEFAULT_DATA_BITS = serial.EIGHTBITS
    DEFAULT_STOP_BITS = serial.STOPBITS_ONE
    DEFAULT_PARITY = serial.PARITY_NONE
    DEFAULT_TIMEOUT = 1.0  # 读写超时（秒）
    
    def __init__(self, parent=None):
        """
        初始化串口管理器
        
        Args:
            parent: 父对象
        """
        super().__init__(parent)
        
        # 串口对象
        self._serial_port: Optional[serial.Serial] = None
        
        # 连接状态
        self._is_connected = False
        
        # 当前连接的串口名
        self._current_port_name = ""

        # 接收缓冲区（用于帧同步与解析）
        self._rx_buffer = bytearray()

        # 轮询读取定时器（目标 50Hz），避免阻塞 UI 线程
        self._read_timer = QTimer(self)
        self._read_timer.setInterval(20)
        self._read_timer.timeout.connect(self._poll_serial)
    
    @staticmethod
    def get_available_ports() -> List[dict]:
        """
        获取可用串口列表
        
        Returns:
            包含串口信息的字典列表，每个字典包含：
            - port_name: 串口名 (如 "COM3")
            - description: 串口描述
            - manufacturer: 制造商
            - serial_number: 序列号
        """
        ports = []
        for port_info in serial.tools.list_ports.comports():
            port_data = {
                'port_name': port_info.device,
                'description': port_info.description,
                'manufacturer': port_info.manufacturer or '',
                'serial_number': port_info.serial_number or '',
            }
            ports.append(port_data)
        return ports
    
    def connect(self, port_name: str) -> bool:
        """
        连接串口
        
        Args:
            port_name: 串口名 (如 "COM3")
            
        Returns:
            连接是否成功
        """
        # 如果已连接，先断开
        if self._is_connected:
            self.disconnect()
        
        try:
            # 创建串口对象
            self._serial_port = serial.Serial(
                port=port_name,
                baudrate=self.DEFAULT_BAUD_RATE,
                bytesize=self.DEFAULT_DATA_BITS,
                stopbits=self.DEFAULT_STOP_BITS,
                parity=self.DEFAULT_PARITY,
                timeout=self.DEFAULT_TIMEOUT,
                write_timeout=self.DEFAULT_TIMEOUT
            )
            
            # 检查是否打开成功
            if self._serial_port.is_open:
                self._is_connected = True
                self._current_port_name = port_name
                self._start_read_loop()
                self.connected.emit()
                return True
            else:
                self.error_occurred.emit(f"无法打开串口 {port_name}")
                return False
                
        except serial.SerialException as e:
            self.error_occurred.emit(f"串口连接失败: {str(e)}")
            return False
        except Exception as e:
            self.error_occurred.emit(f"未知错误: {str(e)}")
            return False
    
    def disconnect(self):
        """断开串口连接"""
        if self._serial_port is not None:
            try:
                if self._serial_port.is_open:
                    self._serial_port.close()
            except Exception:
                pass
            finally:
                self._serial_port = None
        
        self._stop_read_loop()
        self._is_connected = False
        self._current_port_name = ""
        self.disconnected.emit()
    
    def send_command(self, command: bytes) -> bool:
        """
        发送指令
        
        Args:
            command: 要发送的字节数据
            
        Returns:
            发送是否成功
        """
        if not self._is_connected or self._serial_port is None:
            self.error_occurred.emit("串口未连接")
            return False
        
        try:
            # 写入数据
            bytes_written = self._serial_port.write(command)
            
            if bytes_written != len(command):
                self.error_occurred.emit(f"发送不完整: 期望 {len(command)} 字节，实际发送 {bytes_written} 字节")
                return False
            
            # 确保数据发送完成
            self._serial_port.flush()
            return True
            
        except serial.SerialTimeoutException:
            self.error_occurred.emit("发送超时")
            self._handle_serial_error()
            return False
        except serial.SerialException as e:
            self.error_occurred.emit(f"发送失败: {str(e)}")
            self._handle_serial_error()
            return False
        except Exception as e:
            self.error_occurred.emit(f"未知错误: {str(e)}")
            return False
    
    def send_light_switch(self, state: int) -> bool:
        """
        发送开关指令

        Args:
            state: 0=关, 1=开, 2=反转

        Returns:
            发送是否成功
        """
        if state not in (0, 1, 2):
            self.error_occurred.emit("开关指令状态值无效")
            return False

        # 按协议构建帧：0x54 | 0xA5 | 0x01 | state | checksum
        payload = bytes([state])
        frame = self._build_frame(self.CMD_LIGHT_SWITCH, payload)
        return self.send_command(frame)

    def send_light_on(self) -> bool:
        """
        发送开灯指令

        Returns:
            发送是否成功
        """
        return self.send_light_switch(1)
    
    def send_light_off(self) -> bool:
        """
        发送关灯指令

        Returns:
            发送是否成功
        """
        return self.send_light_switch(0)

    def send_light_toggle(self) -> bool:
        """
        发送反转指令

        Returns:
            发送是否成功
        """
        return self.send_light_switch(2)

    def send_brightness(self, brightness: float) -> bool:
        """
        发送亮度指令

        Args:
            brightness: 亮度值，范围 0.0 ~ 1.0

        Returns:
            发送是否成功
        """
        # 保护性裁剪，避免非法值
        safe_value = max(0.0, min(1.0, float(brightness)))
        payload = struct.pack("<f", safe_value)
        frame = self._build_frame(self.CMD_LIGHT_BRIGHTNESS, payload)
        return self.send_command(frame)
    
    def _handle_serial_error(self):
        """处理串口错误，断开连接"""
        self._stop_read_loop()
        self._is_connected = False
        self._current_port_name = ""
        if self._serial_port is not None:
            try:
                if self._serial_port.is_open:
                    self._serial_port.close()
            except Exception:
                pass
            self._serial_port = None
        self.disconnected.emit()

    def _start_read_loop(self):
        """启动串口读取轮询"""
        self._rx_buffer.clear()
        if not self._read_timer.isActive():
            self._read_timer.start()

    def _stop_read_loop(self):
        """停止串口读取轮询"""
        if self._read_timer.isActive():
            self._read_timer.stop()
        self._rx_buffer.clear()

    @staticmethod
    def _calc_checksum(data: bytes) -> int:
        """计算校验和（累加和 % 256）"""
        return sum(data) % 256

    def _build_frame(self, cmd: int, payload: bytes) -> bytes:
        """
        构建协议帧

        帧格式：0x54 | 0xA5 | cmd | payload... | checksum
        """
        body = self.FRAME_HEADER + bytes([cmd]) + payload
        checksum = self._calc_checksum(body)
        return body + bytes([checksum])

    def _poll_serial(self):
        """定时读取串口数据并解析上行帧"""
        if not self._is_connected or self._serial_port is None:
            return

        try:
            waiting = self._serial_port.in_waiting
            if waiting <= 0:
                return

            # 读取缓冲区中的所有可用字节
            data = self._serial_port.read(waiting)
            if not data:
                return

            # 将新数据追加到缓冲区，交由解析器处理
            self._rx_buffer.extend(data)
            self._parse_rx_buffer()
        except serial.SerialException as e:
            self.error_occurred.emit(f"接收失败: {str(e)}")
            self._handle_serial_error()
        except Exception as e:
            self.error_occurred.emit(f"接收异常: {str(e)}")
            self._handle_serial_error()

    def _parse_rx_buffer(self):
        """解析接收缓冲区中的 GPIO 状态帧"""
        header = self.FRAME_HEADER

        while True:
            # 寻找帧头，保证同步
            header_index = self._rx_buffer.find(header)
            if header_index < 0:
                # 若找不到帧头，保留可能的半帧（仅保留最后一个 0x54）
                if self._rx_buffer[-1:] == header[:1]:
                    self._rx_buffer[:] = self._rx_buffer[-1:]
                else:
                    self._rx_buffer.clear()
                return

            if header_index > 0:
                # 丢弃帧头之前的无效数据
                del self._rx_buffer[:header_index]

            # GPIO 上行帧固定 4 字节
            if len(self._rx_buffer) < 4:
                return

            # 取出 4 字节候选帧
            frame = bytes(self._rx_buffer[:4])
            checksum = self._calc_checksum(frame[:3])

            # 校验失败说明可能错位，丢弃 1 字节后重新寻找帧头
            if frame[3] != checksum:
                # 校验失败，丢弃一个字节重新对齐
                del self._rx_buffer[0:1]
                continue

            # 校验通过，解析 GPIO 电平
            gpio_value = frame[2]
            if gpio_value in (0, 1):
                # 有效帧：发出 GPIO 状态信号
                self.gpio_state_changed.emit(bool(gpio_value))

            # 消费当前帧
            del self._rx_buffer[:4]
    
    @property
    def is_connected(self) -> bool:
        """获取连接状态"""
        return self._is_connected
    
    @property
    def current_port_name(self) -> str:
        """获取当前连接的串口名"""
        return self._current_port_name
