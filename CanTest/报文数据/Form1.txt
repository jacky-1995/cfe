using System;
using System.Data;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Forms;
using System.Threading.Tasks;
using System.Threading;
using Bms_log_name;



//********广成科技*************
public enum ECANStatus : uint
{
    /// <summary>
    ///  error
    /// </summary>
    STATUS_ERR = 0x00000,
    /// <summary>
    /// No error
    /// </summary>
    STATUS_OK = 0x00001,


}

public struct CAN_ERR_INFO
{
    public uint ErrCode;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 3)]
    public byte[] Passive_ErrData;
    public byte ArLost_ErrData;

}

public struct INIT_CONFIG
{

    public uint AccCode;
    public uint AccMask;
    public uint Reserved;
    public byte Filter;
    public byte Timing0;
    public byte Timing1;
    public byte Mode;

}

public struct BOARD_INFO
{
    public ushort hw_Version;
    public ushort fw_Version;
    public ushort dr_Version;
    public ushort in_Version;
    public ushort irq_Num;
    public byte can_Num;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 20)]
    public byte[] str_Serial_Num;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 40)]
    public byte[] str_hw_Type;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 4)]
    public ushort[] Reserved;
}

//1.ZLGCAN系列接口卡信息的数据类型。
public struct VCI_BOARD_INFO 
{ 
	public UInt16	hw_Version;
    public UInt16 fw_Version;
    public UInt16 dr_Version;
    public UInt16 in_Version;
    public UInt16 irq_Num;
    public byte can_Num;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst=20)] public byte []str_Serial_Num;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 40)]
    public byte[] str_hw_Type;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 8)]
    public byte[] Reserved;
}


/////////////////////////////////////////////////////
//2.定义CAN信息帧的数据类型。

unsafe public struct VCI_CAN_OBJ  //使用不安全代码
{
    public uint ID;
    public uint TimeStamp;
    public byte TimeFlag;  //
    public byte SendType;  //0 正常发送 1单次正常发送 2自发自收 3单次自发自收
    public byte RemoteFlag;//0数据帧 1远程帧
    public byte ExternFlag;//0标准帧 1扩展帧
    public byte DataLen; //发送长度

    public fixed byte Data[8];
    public fixed byte Reserved[3];

}


////*


//3.定义CAN控制器状态的数据类型。
public struct VCI_CAN_STATUS 
{
    public byte ErrInterrupt;
    public byte regMode;
    public byte regStatus;
    public byte regALCapture;
    public byte regECCapture;
    public byte regEWLimit;
    public byte regRECounter;
    public byte regTECounter;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 4)]
    public byte[] Reserved;
}

//4.定义错误信息的数据类型。
public struct VCI_ERR_INFO 
{
    public UInt32 ErrCode;
    public byte Passive_ErrData1;
    public byte Passive_ErrData2;
    public byte Passive_ErrData3;
    public byte ArLost_ErrData;
}

//5.定义初始化CAN的数据类型
public struct VCI_INIT_CONFIG 
{
    public UInt32 AccCode;
    public UInt32 AccMask;
    public UInt32 Reserved;
    public byte Filter;
    public byte Timing0;
    public byte Timing1;
    public byte Mode;
}

public struct CHGDESIPANDPORT 
{
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 10)]
    public byte[] szpwd;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 20)]
    public byte[] szdesip;
    public Int32 desport;

    public void Init()
    {
        szpwd = new byte[10];
        szdesip = new byte[20];
    }
}
//通讯速率设置
/*
0  5Kbps     T0:0xbf T1:0xFF
1  10Kbps    T0:0x31 T1:0x1c
2  20Kbps    T0:0x18 T1:0x1c
3  40Kbps    T0:0x87 T1:0xFF
4  50Kbps    T0:0x09 T1:0x1c
5  80Kbps    T0:0x83 T1:0xFF
6  100Kbps   T0:0x04 T1:0x1C
7  125Kbps   T0:0x03 T1:0x1C
8  200Kbps   T0:0x81 T1:0xFA
9  250Kbps   T0:0x01 T1:0x1C
10 400Kbps   T0:0x80 T1:0xFA
11 500Kbps   T0:0x00 T1:0x1C
12 666Kbps   T0:0x80 T1:0xB6
13 800Kbps   T0:0x00 T1:0x16
14 1000Kbps  T0:0x00 T1:0x14
*/
//==================================================
public struct MY_CAN_INIT_CONFIG
{
    public UInt32 m_bOpen;   //CAN 状态   默认0 关闭
    public UInt32 m_devtype; //CAN卡选择
    public UInt32 m_devind ; //CAN 索引号 默认0
    public UInt32 m_canind ; //CAN 通道号 默认0
    public UInt32 AccCode;   //CAN 验收码
    public UInt32 AccMask;   //CAN 屏蔽码
    public UInt32 Reserved;
    public byte Filter;     //CAN 滤波 0双滤波 1单滤波
    public byte Timing0;    //波特率 T0
    public byte Timing1;    //波特率 T1
    public byte Mode;       //CAN 模式 0 正常 1只听

}

namespace WindowsApplication1
{
    public partial class Form1 : Form
    {

        const int VCI_USBCAN1 = 3;
        const int VCI_USBCAN2 = 4;
        const int VCI_USBCAN2A = 4;  
        const int VCI_USBCAN_E_U = 20;
        const int VCI_USBCAN_2E_U = 21;
        const int GC_USBCAN  = 0;



        /// <summary>
        /// 
        /// </summary>
        /// <param name="DeviceType"></param>
        /// <param name="DeviceInd"></param>
        /// <param name="Reserved"></param>
        /// <returns></returns>
        /// 
        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_OpenDevice(UInt32 DeviceType, UInt32 DeviceInd, UInt32 Reserved);
        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_CloseDevice(UInt32 DeviceType, UInt32 DeviceInd);
        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_InitCAN(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd, ref VCI_INIT_CONFIG pInitConfig);
        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_ReadBoardInfo(UInt32 DeviceType, UInt32 DeviceInd, ref VCI_BOARD_INFO pInfo);
        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_ReadErrInfo(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd, ref VCI_ERR_INFO pErrInfo);
        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_ReadCANStatus(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd, ref VCI_CAN_STATUS pCANStatus);

        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_GetReference(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd, UInt32 RefType, ref byte pData);
        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_SetReference(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd, UInt32 RefType, ref byte pData);

        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_GetReceiveNum(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd);
        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_ClearBuffer(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd);

        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_StartCAN(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd);
        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_ResetCAN(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd);

        [DllImport("controlcan.dll")]
        static extern UInt32 VCI_Transmit(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd, ref VCI_CAN_OBJ pSend, UInt32 Len);

        //[DllImport("controlcan.dll")]
        //static extern UInt32 VCI_Receive(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd, ref VCI_CAN_OBJ pReceive, UInt32 Len, Int32 WaitTime);
        [DllImport("controlcan.dll", CharSet = CharSet.Ansi)]
        static extern UInt32 VCI_Receive(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd, IntPtr pReceive, UInt32 Len, Int32 WaitTime);

        /// <summary>
        /// 广成科技上位机动态库调用
        /// </summary>
        [DllImport("ECANVCI64.dll", EntryPoint = "OpenDevice")]
        public static extern ECANStatus OpenDevice(
        UInt32 DeviceType,
        UInt32 DeviceInd,
        UInt32 Reserved);

        [DllImport("ECANVCI64.dll", EntryPoint = "CloseDevice")]
        public static extern ECANStatus CloseDevice(
            UInt32 DeviceType,
            UInt32 DeviceInd);


        [DllImport("ECANVCI64.dll", EntryPoint = "InitCAN")]
        public static extern ECANStatus InitCAN(
            UInt32 DeviceType,
            UInt32 DeviceInd,
            UInt32 CANInd,
            ref INIT_CONFIG InitConfig);


        [DllImport("ECANVCI64.dll", EntryPoint = "StartCAN")]
        public static extern ECANStatus StartCAN(
            UInt32 DeviceType,
            UInt32 DeviceInd,
            UInt32 CANInd);


        [DllImport("ECANVCI64.dll", EntryPoint = "ResetCAN")]
        public static extern ECANStatus ResetCAN(
            UInt32 DeviceType,
            UInt32 DeviceInd,
            UInt32 CANInd);


        [DllImport("ECANVCI64.dll", EntryPoint = "Transmit")]
        public static extern ECANStatus Transmit(
            UInt32 DeviceType,
            UInt32 DeviceInd,
            UInt32 CANInd,
            VCI_CAN_OBJ[] Send,
            UInt16 length);


        [DllImport("ECANVCI64.dll", EntryPoint = "Receive")]
        public static extern ECANStatus Receive(
            UInt32 DeviceType,
            UInt32 DeviceInd,
            UInt32 CANInd,
            /*out VCI_CAN_OBJ Receive*/IntPtr pReceive ,
            UInt32 length,
            UInt32 WaitTime);

        [DllImport("ECANVCI64.dll", EntryPoint = "ReadErrInfo")]
        public static extern ECANStatus ReadErrInfo(
            UInt32 DeviceType,
            UInt32 DeviceInd,
            UInt32 CANInd,
            out CAN_ERR_INFO ReadErrInfo);



        [DllImport("ECANVCI64.dll", EntryPoint = "ReadBoardInfo")]
        public static extern ECANStatus ReadBoardInfo(
            UInt32 DeviceType,
            UInt32 DeviceInd,
            out BOARD_INFO ReadErrInfo);


        [DllImport("ECANVCI64.dll", EntryPoint = "GetReceiveNum")]
        public static extern UInt32 GetReceiveNum(UInt32 DeviceType, UInt32 DeviceInd, UInt32 CANInd);

        //==================================================================================
        UInt32[] m_arrdevtype = new UInt32[20];
        //=====================个人定义=====================================
        /*
         *
         *协议文件
         *
         */ 
        public enum Cvs_List_ID : int //数据表Row ID 
        {
            CLASS1_0 = 0, CLASS1_1, CLASS2_0, CLASS2_1, NAME1_0, NAME1_1, ADDRESS, START_BIT, BIT_LENGHT, DATA__TYPE, UNIT, OFFSET, BASE, MAX, MIN, R_W
        };
        public ushort[] List_Base_Addr = { 0X000000, 0X001000, 0X002000, 0X003000, 0X004000, 0X005000, 0X006000, 0X007000,0X008000 };//Base 地址列表
        public enum Tree_List_enum : int
        {   //综合信息        参数信息        运行监控      运行记录     系统监控    预留          动作历史记录         簇信息           Pack 信息
            GENERAL_INFO = 0, PARAMETER_INFO, MONITOR_INFO, RECORD_INFO, SYSTEM_INFO,DEVICE_INFO, HISTORY_FAULT_INFO, CLUSTER_INFO,PACK_INFO
        };
        public struct Data_Info_Def
        {
            public UInt16 Reg_addr;     //映射地址
            public Byte Start_bit;    //起始位
            public Byte Bit_len;      //位长
            public string Data_type;    //数据类型
            public string Data_name;    //数据类型
            public Int32 Reg_Max;      //映射地址                     
            public Int32 Reg_Min;      //映射地址 
            public UInt16 Base_Reg_addr;//映射地址
        }

        public struct Page_Control_Def
        {
            public ushort Function_Control;      //主功能控制   1 数据读写  2 OTA 升级  
            public ushort Tree_Gridview_Control; //数列表页面切换显示参数
            public ushort Page_Gridview_ID;      //页面指针 只做页面ID先
            public ushort ReadWriteDelay;        //读写延时 控制读取频率

        }
        /*
         * 协议相关定义变量
         */
        const Byte CAN_PC_TX_STATE = 0x0;   //PC端发送 设备端接收
        const Byte CAN_DEV_TX_STATE = 0x1;   //设备端发送 PC端就接收

        const Byte START_FRAME = 0x00; //起始帧  PC->DEV->PC
        const Byte INFO_FRAME = 0x01; //信息帧  PC->DEV->PC
        const Byte DATA_FRAME = 0x02; //数据帧  DEV->PC->DEV 循环
        const Byte END_FRAME = 0x03; //结束帧  DEV->PC 结束退出
        const Byte STOP_JUMP = 0x07; //禁止跳转  仅在boot有效


        //BAT CAN FUN CODE 功能码定义
        const Byte CAN_FUN_CODE_IDLE = 0x0;//空闲功能码 //广播 和同步 部分功能码可以在特殊ID中实现
        const Byte CAN_FUN_CODE_READ = 0x1;//读取功能码
        const Byte CAN_FUN_CODE_WRITE = 0x2;//写入功能码
        const Byte CAN_FUN_CODE_CONTROL_1 = 0x3;//紧急控制码   
        const Byte CAN_FUN_CODE_CONTROL_2 = 0x4;//紧急控制码
        const Byte CAN_FUN_CODE_SYN = 0x5;//同步功能码
        const Byte CAN_FUN_CODE_BOOT = 0X6;//BOOT功能码
        /*
         * ...
         */
        const Byte CAN_FUN_CODE_COMM = 0X9;//通讯识别功能码 此功能码用于主从机识别阶段
        //升级文件信息控制
        public struct File_info
        {
            public FileStream fileStream;
            public string fileName;
            public long file_size_byte;
            public UInt32 Max_kb;
            public char[] PROGRAM_BUILD_TIME;
            public UInt32 HARDWARE_VERSION;
            public UInt32 SOFTWARE_VERSION;
            public UInt16 Request_Pack_Data;   //请求数据包号
            public Byte[] File_Bin_Buff;//最大1MB  文件缓存

        };
        //CAN ID 位分解元素
        public struct Can_Comm_id_bit
        {
            public Byte Dev_SN;
            public Byte Dev_Addr;
            public Byte Fun_code;
            public Byte Data_status;
            public Byte Frame_len;
            public Byte Boot_Code;
            public Byte Num;
        }
        //OTA 运行变量
        public struct Can_Boot_ota_var
        {

            public uint Can_Recive_cnt;//接收帧统计计数
            public uint Can_Send_cnt;//接收帧统计计数
            public uint Can_Recive_Point;//接收缓存指针
            public uint CircleToReadPointer;
            public UInt32 Request_Pack_Data;//请求数据包号
            public UInt32 Can_Send_timeout;
            public UInt32 Can_Recive_timeout;
        };
        public struct Can_Boot_ota
        {
            //============================
            public byte RW_Enable;    //读写控制 0读取 1写入 2 暂停
            public ushort Base_addr;    //当前映射表的基础地址
            public ushort Sub_addr;    //子地址用于切换
            public ushort PackOffset;  //
            public ushort RW_RegNum;    //读写寄存器数量
            public ushort Reg_Address;  //地址起始数据
            public ushort SetReg_Address;  //地址起始数据
            public ushort SetRW_ByteNum;    //读写寄存器数量

            //=========================================
            public int Row_Index;      //选择的行号相当于数据指针
            public Byte[] T_Buff;    //参数设置缓存数组
            //============================          
            public uint Can_Boot_ID;//ID
            public Byte Dev_SN;     //根据设备类型改动暂时固定
            public Byte Dev_Addr;   //读写地址 正式需要用户输入
            public Byte Fun_code;   //Boot 模式识别码 固定
            public Byte Data_status;//默认PC端发送
            public Byte Frame_len;  //默认固定0
            public Byte Boot_Code;  //默认第一帧标识符
            public Byte[] Data;     //8byte 字节数据
            public VCI_CAN_OBJ[] Can_rdata;//CAN 接收缓存
            public VCI_CAN_OBJ[] Can_tdata;//CAN 接收缓存
            public byte[,] Rx_buf;
            //===========================================
            public uint Recive_OK_Flag;
            public uint Can_Boot_Ota_Step;//OTA 步骤状态切换
            public Byte Can_Boot_state;  //1 升级状态  0 其它状态
            public uint Recive_count_old;
            public UInt32 Recive_Idle_Time;
            public Can_Boot_ota_var Variable;
            //===========================================
            public Can_Comm_id_bit Recive_id_Sorting;//解析接收到的ID 分选 用于在线程中
            public Can_Comm_id_bit Recive_id;//解析接收到的ID
            public Can_Comm_id_bit Recive_id_Filter;//筛选因子 默认为FF时不做筛选其它为有效筛选
            public Page_Control_Def Page_Control;//页面显示控制
            //===========================================
            public File_info File_Info;
        };
        public uint RX_BUFF_MAX_NUM = 1000; //接收帧缓存最大长度
        public uint TX_BUFF_MAX_NUM = 200;  //发送帧缓存最大长度

        //==========================================================
        Data_Info_Def[] Data_Info_List = new Data_Info_Def[1024];//暂时定义为1024

        public static DateTime MyDateTime = DateTime.Now; //系统时间变量
        public UInt32 SysTime_1ms_Count = 0;//计时器
        Object[] BMS_log_Buff = new Object[500];//

        Bms_log_name.Bms_log Bmsfile_log = new Bms_log_name.Bms_log();//BMS 上位机文件日志

        Thread ReadWrite_thread = null;
        Thread Ota_thread = null;
        //==========================================================
        MY_CAN_INIT_CONFIG my_Can_Config =new MY_CAN_INIT_CONFIG();
        Can_Boot_ota g_cna_boot_ota;


        //==============文件地址=========================
        private string path;
        public string Path { get { return Path; } set { path = value; } }
        private delegate void NowDownloadProgress(UInt32 nowValue);//修饰符  delegate  返回值类型  委托名 ( 参数列表 );

        //***************************************************
        public const int SEND_MSG_BUF_MAX = 0x2710;
        public VCI_CAN_OBJ[] gSendMsgBuf;
        public uint gSendMsgBufHead;
        public uint gSendMsgBufTail;

        public Form1()
        {
            this.gSendMsgBuf = new VCI_CAN_OBJ[SEND_MSG_BUF_MAX];
            this.gSendMsgBufHead = 0;
            this.gSendMsgBufTail = 0;


            InitializeComponent();
            //==============控件缩放控制==================================
            MainWinFormWidth = this.Width;
            MainWinFormHeight = this.Height;
            setTag(this);
            //==================CAN初始化配置============================
            my_Can_Config.m_bOpen=0;  //CAN 状态   默认0 关闭
            my_Can_Config.m_devtype=2;//CAN卡选择
            my_Can_Config.m_devind=0; //CAN 索引号 默认0
            my_Can_Config.m_canind=0; //CAN 通道号 默认0
            my_Can_Config.AccCode= 0x00000000;//CAN 验收码
            my_Can_Config.AccMask= 0xFFFFFFFF;//CAN 屏蔽码
            my_Can_Config.Reserved=0;//预留
            my_Can_Config.Filter=0;//CAN 滤波 0双滤波 1单滤波
            my_Can_Config.Timing0=0x00;//波特率 T0 500k
            my_Can_Config.Timing1=0x1c;//波特率 T1
            my_Can_Config.Mode=0;//CAN 模式 0 正常 1只听
            //=================参数初始化定义========================

            //=================参数初始化配置========================
            //参数初始化
            g_cna_boot_ota.Dev_SN = 0x01;//根据设备类型改动暂时固定
            g_cna_boot_ota.Dev_Addr = 0x01;   //暂时默认需要 正式需要用户输入
            g_cna_boot_ota.Fun_code = 0x01;   //Boot 模式识别码 固定
            g_cna_boot_ota.Data_status = CAN_PC_TX_STATE;//默认PC端发送
            g_cna_boot_ota.Frame_len = 0; //默认固定0
            g_cna_boot_ota.Boot_Code = START_FRAME;//默认第一帧标识符
            g_cna_boot_ota.Data = new byte[8];
            g_cna_boot_ota.File_Info.PROGRAM_BUILD_TIME = new char[12];
            g_cna_boot_ota.File_Info.File_Bin_Buff = new byte[1024 * 1024];//
            g_cna_boot_ota.Can_rdata = new VCI_CAN_OBJ[10000];
            g_cna_boot_ota.Can_tdata = new VCI_CAN_OBJ[200];
            g_cna_boot_ota.Rx_buf = new Byte[9,2400];
            g_cna_boot_ota.T_Buff = new Byte[20];

            g_cna_boot_ota.Recive_id_Filter.Dev_SN = 0xFF;
            g_cna_boot_ota.Recive_id_Filter.Dev_Addr = 0xFF;
            g_cna_boot_ota.Recive_id_Filter.Fun_code = 0xFF;
            g_cna_boot_ota.Recive_id_Filter.Data_status = 0xFF;
            g_cna_boot_ota.Recive_id_Filter.Frame_len = 0xFF;
            g_cna_boot_ota.Recive_id_Filter.Boot_Code = 0xFF;
            g_cna_boot_ota.Recive_id_Filter.Num = 0xFF;

            //参数初始化
            g_cna_boot_ota.Dev_SN = 0x01;//根据设备类型改动暂时固定
            g_cna_boot_ota.Dev_Addr = 0x01;   //暂时默认需要 正式需要用户输入
            g_cna_boot_ota.Fun_code = CAN_FUN_CODE_READ;   //Boot 模式识别码 固定
            g_cna_boot_ota.Data_status = CAN_PC_TX_STATE;//默认PC端发送
            g_cna_boot_ota.Frame_len = 0; //帧长度 //***************************
            g_cna_boot_ota.Boot_Code = 0;//默认 0

            g_cna_boot_ota.Page_Control.Tree_Gridview_Control = (ushort)Tree_List_enum.GENERAL_INFO;//初始默认页面;
            g_cna_boot_ota.Base_addr = List_Base_Addr[(ushort)Tree_List_enum.GENERAL_INFO];
            g_cna_boot_ota.RW_RegNum = 0x36;
            //================页面初始化===============================
            ParameterInitGridview(g_cna_boot_ota.Page_Control.Tree_Gridview_Control);
            //================数据文件初始化==========================
            Bmsfile_log.bms_log_main();
            //================设置页面关闭============================
            groupBox_Data_set.Visible = false;
            textBox1_recive.Visible = false;
            groupBox2.Visible = false;
            comboBox2.Text = "0";
            checkBox4.Checked = false;
            comboBox3_packaddr.Text = "0";
        }

        private void Form1_Load(object sender, EventArgs e)
        {
            //======================================
            Int32 curindex = 0;
            comboBox_devtype.Items.Clear();
            curindex = comboBox_devtype.Items.Add("USBCAN1(I+)");
            m_arrdevtype[curindex] =  VCI_USBCAN1;
            curindex = comboBox_devtype.Items.Add("USBCAN2(II+)");
            m_arrdevtype[curindex] = VCI_USBCAN2 ;
            curindex = comboBox_devtype.Items.Add("USBCAN2A");
            m_arrdevtype[curindex] = VCI_USBCAN2A ;           
            curindex = comboBox_devtype.Items.Add("USBCAN_E_U");
            m_arrdevtype[curindex] = VCI_USBCAN_E_U;
            curindex = comboBox_devtype.Items.Add("USBCAN_2E_U");
            m_arrdevtype[curindex] = VCI_USBCAN_2E_U;
            curindex = comboBox_devtype.Items.Add("GC_USBCAN");
            m_arrdevtype[curindex] = GC_USBCAN;

            comboBox_devtype.SelectedIndex = 0;//默认CAN卡 周立功CAN1
            comboBox_devtype.MaxDropDownItems = comboBox_devtype.Items.Count;

            comboBox1_BMS_Dev.Text = "BMS_32S_XH_High_Voltage";
            comboBox1.Text = "1";
        }

        private void Form1_FormClosed(object sender, FormClosedEventArgs e)
        {
            Bmsfile_log.Qit_log(1);//释放资源
            try
            {
                if (ReadWrite_thread != null)
                    ReadWrite_thread.Abort();//中止线程 
                if (Ota_thread != null)
                    Ota_thread.Abort();//中止线程 

            }
            catch (Exception ex)
            {
                Console.WriteLine("异常！！！" + ex);
            }

            if (my_Can_Config.m_bOpen == 1)
            {
                if (my_Can_Config.m_devtype == GC_USBCAN)
                {
                    CloseDevice(1, 0);
                }
                else
                VCI_CloseDevice(my_Can_Config.m_devtype, my_Can_Config.m_devind);
            }
        }

        /**
        * @brief  : Can_id_Analysis 数据包
        * @param  ：CAN ID 构成 分解变量
        * @return ：返回检查结果
        * @details：接收ID合法性初步校验
        **/
        private UInt32 Can_id_Analysis_0(UInt32 can_id)//29 bit can id
        {
            UInt32 Base_Can_ID = 0xFF;//错误
            Byte Dev_SN = 0, Dev_Addr = 0, Fun_code = 0, Data_status = 0, Frame_len = 0, Boot_Code = 0, Num = 0;
            /*参数检查 */
            if (can_id > 1000)
            {
                Dev_SN = (Byte)((can_id >> 26) & 0x07); //3 bit有效值  SN码赋值
                Dev_Addr = (Byte)((can_id >> 21) & 0x1F); //5 bit有效值  地址赋值
                Fun_code = (Byte)((can_id >> 17) & 0x0F); //4 bit有效值  功能码
                Data_status = (Byte)((can_id >> 14) & 0x07); //3 bit有效值  帧方向
                Frame_len = (Byte)((can_id >> 11) & 0x07); //3 bit有效值  帧方向
                Boot_Code = (Byte)((can_id >> 8) & 0x07); //3 bit有效值  识别码 预留位
                Num = (Byte)((can_id >> 0) & 0xFF); //8 bit有效值  序号位


                if (g_cna_boot_ota.Recive_id_Filter.Dev_SN != 0xFF //
                    && Dev_SN != g_cna_boot_ota.Recive_id_Filter.Dev_SN) //筛选设备识别码
                {
                    return 0xFF;
                }
                if (g_cna_boot_ota.Recive_id_Filter.Dev_Addr != 0xFF
                    && Dev_Addr != g_cna_boot_ota.Recive_id_Filter.Dev_Addr)//筛选设备地址
                {
                    return 0xFE;
                }
                if (g_cna_boot_ota.Recive_id_Filter.Fun_code != 0xFF
                    && Fun_code != g_cna_boot_ota.Recive_id_Filter.Fun_code)//筛选设备地址功能码识别
                {
                    return 0xFD;
                }
                if (g_cna_boot_ota.Recive_id_Filter.Data_status != 0xFF
                    && Data_status == g_cna_boot_ota.Recive_id_Filter.Data_status)//接收数据方向筛选
                {
                    return 0xFC;
                }


                if (Dev_SN < 8 && Dev_Addr < 32 && Fun_code < 16 && Data_status < 8 && Frame_len < 8 && Boot_Code < 8 && Num < 128)//校验
                {
                    g_cna_boot_ota.Recive_id_Sorting.Dev_SN = Dev_SN;
                    g_cna_boot_ota.Recive_id_Sorting.Dev_Addr = Dev_Addr;
                    g_cna_boot_ota.Recive_id_Sorting.Fun_code = Fun_code;
                    g_cna_boot_ota.Recive_id_Sorting.Data_status = Data_status;
                    g_cna_boot_ota.Recive_id_Sorting.Frame_len = Frame_len;
                    g_cna_boot_ota.Recive_id_Sorting.Boot_Code = Boot_Code;
                    g_cna_boot_ota.Recive_id_Sorting.Num = Num;

                    Base_Can_ID = 0x01;//正确
                    return Base_Can_ID;
                }
                else
                {
                    g_cna_boot_ota.Recive_id_Sorting.Dev_SN = 0;
                    g_cna_boot_ota.Recive_id_Sorting.Dev_Addr = 0;
                    g_cna_boot_ota.Recive_id_Sorting.Fun_code = 0;
                    g_cna_boot_ota.Recive_id_Sorting.Data_status = 0;
                    g_cna_boot_ota.Recive_id_Sorting.Frame_len = 0;
                    g_cna_boot_ota.Recive_id_Sorting.Boot_Code = 0;
                    g_cna_boot_ota.Recive_id_Sorting.Num = 0;
                    //校验失败
                    Base_Can_ID = 0xFF;
                }
            }
            else
            {
                //校验失败
                Base_Can_ID = 0xFF;
            }

            return Base_Can_ID;
        }
        /**
        * @brief  : Can_id_Analysis 数据包
        * @param  ：CAN ID 构成 分解变量
        * @return ：返回检查结果
        * @details：接收ID合法性初步校验
        **/
        /**
        * @brief  : Boot_id_Generate_1 数据包
        * @param  ：CAN ID 构成 分解变量
        * @return ：Base_Can_ID  如果返回0xFF则输入形参错误
        * @details：BOOT 上位机功能ID生成
        **/
        private UInt32 Boot_id_Generate_1(Byte Dev_SN, Byte Dev_Addr, Byte Fun_code, Byte Data_status, Byte Frame_len, Byte Boot_Code, Byte Num)//
        {
            UInt32 Base_Can_ID = 0xFF;
            /*参数检查 */
            if (Dev_SN < 8 && Dev_Addr < 32 && Fun_code < 16 && Data_status < 8 && Frame_len < 8 && Boot_Code < 8 && Num < 129)//
            {
                Base_Can_ID = 0;
                Base_Can_ID |= (UInt32)(Dev_SN << 26);  // SN码赋值
                Base_Can_ID |= (UInt32)(Dev_Addr << 21);//地址赋值
                Base_Can_ID |= (UInt32)(Fun_code << 17);//功能码
                Base_Can_ID |= (UInt32)(Data_status << 14);//帧方向
                Base_Can_ID |= (UInt32)(Frame_len << 11);//帧长度 
                Base_Can_ID |= (UInt32)(Boot_Code << 8);//boot ID 识别码
                Base_Can_ID |= (UInt32)(Num << 0);       //boot ID 帧序号
            }

            return Base_Can_ID;
        }
        private UInt32 Can_id_Analysis(UInt32 can_id)//29 bit can id
        {
            UInt32 Base_Can_ID = 0xFF;//错误
            Byte Dev_SN = 0, Dev_Addr = 0, Fun_code = 0, Data_status = 0, Frame_len = 0, Boot_Code = 0, Num = 0;
            /*参数检查 */
            if (can_id > 1000)
            {
                Dev_SN = (Byte)((can_id >> 26) & 0x07); //3 bit有效值  SN码赋值
                Dev_Addr = (Byte)((can_id >> 21) & 0x1F); //5 bit有效值  地址赋值
                Fun_code = (Byte)((can_id >> 17) & 0x0F); //4 bit有效值  功能码
                Data_status = (Byte)((can_id >> 14) & 0x07); //3 bit有效值  帧方向
                Frame_len = (Byte)((can_id >> 11) & 0x07); //3 bit有效值  帧方向
                Boot_Code = (Byte)((can_id >> 8) & 0x07); //3 bit有效值  识别码 预留位
                Num = (Byte)((can_id >> 0) & 0xFF); //8 bit有效值  序号位


                if (g_cna_boot_ota.Recive_id_Filter.Dev_SN != 0xFF //
                    && Dev_SN != g_cna_boot_ota.Recive_id_Filter.Dev_SN) //筛选设备识别码
                {
                    return 0xFF;
                }
                if (g_cna_boot_ota.Recive_id_Filter.Dev_Addr != 0xFF
                    && Dev_Addr != g_cna_boot_ota.Recive_id_Filter.Dev_Addr)//筛选设备地址
                {
                    return 0xFE;
                }
                if (g_cna_boot_ota.Recive_id_Filter.Fun_code != 0xFF
                    && Fun_code != g_cna_boot_ota.Recive_id_Filter.Fun_code)//筛选设备地址功能码识别
                {
                    return 0xFD;
                }
                if (g_cna_boot_ota.Recive_id_Filter.Data_status != 0xFF
                    && Data_status == g_cna_boot_ota.Recive_id_Filter.Data_status)//接收数据方向筛选
                {
                    return 0xFC;
                }


                if (Dev_SN < 8 && Dev_Addr < 32 && Fun_code < 16 && Data_status < 8 && Frame_len < 8 && Boot_Code < 8 && Num < 128)//校验
                {
                    g_cna_boot_ota.Recive_id.Dev_SN = Dev_SN;
                    g_cna_boot_ota.Recive_id.Dev_Addr = Dev_Addr;
                    g_cna_boot_ota.Recive_id.Fun_code = Fun_code;
                    g_cna_boot_ota.Recive_id.Data_status = Data_status;
                    g_cna_boot_ota.Recive_id.Frame_len = Frame_len;
                    g_cna_boot_ota.Recive_id.Boot_Code = Boot_Code;
                    g_cna_boot_ota.Recive_id.Num = Num;

                    Base_Can_ID = 0x01;//正确
                    return Base_Can_ID;
                }
                else
                {
                    g_cna_boot_ota.Recive_id.Dev_SN = 0;
                    g_cna_boot_ota.Recive_id.Dev_Addr = 0;
                    g_cna_boot_ota.Recive_id.Fun_code = 0;
                    g_cna_boot_ota.Recive_id.Data_status = 0;
                    g_cna_boot_ota.Recive_id.Frame_len = 0;
                    g_cna_boot_ota.Recive_id.Boot_Code = 0;
                    g_cna_boot_ota.Recive_id.Num = 0;
                    //校验失败
                    Base_Can_ID = 0xFF;
                }
            }
            else
            {
                //校验失败
                Base_Can_ID = 0xFF;
            }

            return Base_Can_ID;
        }

        private void buttonConnect_Click(object sender, EventArgs e)

        {
           
            if (Convert.ToByte(comboBox1.Text) != 0)
            {
                g_cna_boot_ota.Dev_Addr = Convert.ToByte(comboBox1.Text);   //暂时默认需要 正式需要用户输入
            }

            if (checkBox1.Checked == false)//正常模式
            {
                ParameterInitGridview(g_cna_boot_ota.Page_Control.Tree_Gridview_Control);
            }
            else//监听模式
            {
                ParameterInitGridview_1(0);
            }

            if (my_Can_Config.m_bOpen == 1)
            {
                if (my_Can_Config.m_devtype == GC_USBCAN)
                {
                    CloseDevice(1, my_Can_Config.m_devind);
                }
                else
                {
                    VCI_CloseDevice(my_Can_Config.m_devtype, my_Can_Config.m_devind);
                }
                my_Can_Config.m_bOpen = 0;
            }
            else
            {
                my_Can_Config.m_devtype = m_arrdevtype[comboBox_devtype.SelectedIndex];//CAN卡选择

                if (my_Can_Config.m_devtype == GC_USBCAN)
                {
                    if (OpenDevice(1, 0, 0) != ECANStatus.STATUS_OK)
                    {
                        MessageBox.Show("Open device fault!", "Error!", MessageBoxButtons.OK, MessageBoxIcon.Error);
                        return;
                    }
                    INIT_CONFIG config = new INIT_CONFIG();
                    config.AccCode = my_Can_Config.AccCode;
                    config.AccMask = my_Can_Config.AccMask;
                    config.Timing0 = my_Can_Config.Timing0;
                    config.Timing1 = my_Can_Config.Timing1;
                    config.Filter = my_Can_Config.Filter;
                    config.Mode = my_Can_Config.Mode;
                    //Set can1 baud
                    if (InitCAN(1, 0, 0, ref config) != ECANStatus.STATUS_OK)
                    {

                        MessageBox.Show("Init can fault!", "Error!", MessageBoxButtons.OK, MessageBoxIcon.Error);

                        CloseDevice(1, 0);
                        return;
                    }
                    //Start Can1

                    if (StartCAN(1, 0, 0) == ECANStatus.STATUS_OK)
                    {
                       // MessageBox.Show("Start CAN1 Success");
                        my_Can_Config.m_bOpen = 1;
                        
                    }
                    else
                    {
                        MessageBox.Show("Start Fault");
                    }

                }
                else
                {                          

                    try
                    {
                        my_Can_Config.m_devind = Convert.ToByte(comboBox2.Text);//索引号
                    }
                    catch (Exception ex)
                    {
                        my_Can_Config.m_devind = 0;
                    }
                    my_Can_Config.m_canind = 0;//通道号
                    if (VCI_OpenDevice(my_Can_Config.m_devtype, my_Can_Config.m_devind, 0) == 0)//
                    {
                        MessageBox.Show("打开设备失败,请检查设备类型和设备索引号是否正确", "错误",
                                MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
                        return;
                    }

                    my_Can_Config.m_bOpen = 1;
                    VCI_INIT_CONFIG config = new VCI_INIT_CONFIG();
                    config.AccCode = my_Can_Config.AccCode;
                    config.AccMask = my_Can_Config.AccMask;
                    config.Timing0 = my_Can_Config.Timing0;
                    config.Timing1 = my_Can_Config.Timing1;
                    config.Filter = my_Can_Config.Filter;
                    config.Mode = my_Can_Config.Mode;
                    VCI_InitCAN(my_Can_Config.m_devtype, my_Can_Config.m_devind, my_Can_Config.m_canind, ref config);
                    VCI_StartCAN(my_Can_Config.m_devtype, my_Can_Config.m_devind, my_Can_Config.m_canind);
                }
            }

            buttonConnect.Text = my_Can_Config.m_bOpen == 1?"断开":"连接";
            timer_rec.Enabled = my_Can_Config.m_bOpen == 1?true:false;

            if (my_Can_Config.m_bOpen == 0)//启动CAN 
                return;

            if (ReadWrite_thread==null)
             ReadWrite_thread = start_ReadWritethread();//CAN 通讯 读取过程函数
            if (Ota_thread == null)
            {
               // Ota_thread = start_Otathread();
            }


        }
        public uint GetId(uint id)
        {
            const uint CAN_ID_FLAG = 0x1FFFFFFFU; /* id */
            return id & CAN_ID_FLAG;
        }
        /**
        * @brief  : Boot_id_Generate
        * @param  ：CAN ID 构成 分解变量
        * @return ：Base_Can_ID  如果返回0xFF则输入形参错误
        * @details：BOOT 上位机功能ID生成
        **/
        private UInt32 Boot_id_Generate(Byte Dev_SN, Byte Dev_Addr, Byte Fun_code, Byte Data_status, Byte Frame_len, Byte Boot_Code)
        {
            UInt32 Base_Can_ID = 0xFF;
            /*参数检查 */
            if (Dev_SN < 8 && Dev_Addr < 32 && Fun_code < 16 && Data_status < 8 && Frame_len < 8 && Boot_Code < 8)//
            {
                Base_Can_ID = 0;
                Base_Can_ID |= (UInt32)(Dev_SN << 26);  // SN码赋值
                Base_Can_ID |= (UInt32)(Dev_Addr << 21);//地址赋值
                Base_Can_ID |= (UInt32)(Fun_code << 17);//功能码
                Base_Can_ID |= (UInt32)(Data_status << 14);//帧方向
                Base_Can_ID |= (UInt32)(Frame_len << 11);//帧长度 
                Base_Can_ID |= (UInt32)(Boot_Code << 8);//boot ID 识别码
            }

            return Base_Can_ID;
        }
        public uint MakeCanId(uint id, int eff, int rtr, int err)//1:extend frame 0:standard frame
        {
            uint ueff = (uint)(!!(Convert.ToBoolean(eff)) ? 1 : 0);
            uint urtr = (uint)(!!(Convert.ToBoolean(rtr)) ? 1 : 0);
            uint uerr = (uint)(!!(Convert.ToBoolean(err)) ? 1 : 0);
            return id | ueff << 31 | urtr << 30 | uerr << 29;
        }
        /**
        * @brief  : start_ReadWritethread
        * @param  ：无
        * @return ：无
        * @details：启动MODBUS_RTU读写线程
        **/
        public Thread start_ReadWritethread()//MODBUS 通讯 读取过程函数
        {
            ThreadStart ReadWriteProcess = new ThreadStart(CanComm_ReadWriteProcess);
            Thread Modbus_ReadWriteProcess = new Thread(ReadWriteProcess);
            Modbus_ReadWriteProcess.Name = "读写线程";
            //Modbus_ReadWriteProcess.Priority(3);
            Modbus_ReadWriteProcess.Start();
            Console.WriteLine("线程启动成功");
            //Console.ReadKey();
            return Modbus_ReadWriteProcess;
        }
        /**
        * @brief  : start_ReadWritethread
        * @param  ：无
        * @return ：无
        * @details：启动MODBUS_RTU读写线程
        **/
        public Thread start_Otathread()//MODBUS 通讯 读取过程函数
        {
            ThreadStart OtaProcess = new ThreadStart(Bms_Boot_Ota_process);
            Thread CAN_OTAProcess = new Thread(OtaProcess);
            CAN_OTAProcess.Name = "OTA线程";
            //Modbus_ReadWriteProcess.Priority(3);
            CAN_OTAProcess.Start();
            Console.WriteLine("OTA线程启动成功");
            //Console.ReadKey();
            return CAN_OTAProcess;
        }

        UInt16 BMUStep = 0;
        /**
        * @brief  : ModbusComm_ReadWriteProcess
        * @param  ：无
        * @return ：无
        * @details：MODBUS_RTU读写过程函数
        **/
        unsafe private void CanComm_ReadWriteProcess()
        {
            
            UInt32 rx_len = new UInt32();
            g_cna_boot_ota.Can_Boot_Ota_Step = 0;//初始启动状态 
            g_cna_boot_ota.Variable.Can_Recive_Point = 0;

            VCI_CAN_OBJ Can_rdata_t = new VCI_CAN_OBJ();//CAN 接收缓存临时变量 
                
            while (true)
            {
                //*************总线数据接收**************************************************************************

                rx_len = VCI_GetReceiveNum(my_Can_Config.m_devtype, my_Can_Config.m_devind, my_Can_Config.m_canind);                
                if (rx_len > 0)
                {
                    g_cna_boot_ota.Recive_Idle_Time = GetRunTime();//获取更读取时间
                    g_cna_boot_ota.Recive_count_old = 0;
                    //==============================================================================================
                    IntPtr pt = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(VCI_CAN_OBJ)) * 1000);//接收长度        1000

                    rx_len = VCI_Receive(my_Can_Config.m_devtype, my_Can_Config.m_devind, my_Can_Config.m_canind, pt, 1000, 0);

                    
                    for (UInt32 i = 0; i < rx_len; i++)
                    {
                        Can_rdata_t = (VCI_CAN_OBJ)Marshal.PtrToStructure((IntPtr)((UInt32)pt + i * Marshal.SizeOf(typeof(VCI_CAN_OBJ))), typeof(VCI_CAN_OBJ));


                         //4 bit有效值  功能码
                        //**********接收ID筛选 只接收读取功能码的帧********************************************************************
                                                                           
                        if (Can_rdata_t.ID != 0&& (((Byte)((Can_rdata_t.ID >> 17) & 0x0F) == CAN_FUN_CODE_READ)|| ((Byte)((Can_rdata_t.ID >> 17) & 0x0F) == CAN_FUN_CODE_BOOT)) && Can_id_Analysis_0(Can_rdata_t.ID) == 1)//校验接收完成
                        {
                            if (checkBox1.Checked == false&& (g_cna_boot_ota.Dev_Addr == g_cna_boot_ota.Recive_id_Sorting.Dev_Addr))//正常模式 //地址筛选
                            {
                                g_cna_boot_ota.Can_rdata[g_cna_boot_ota.Variable.Can_Recive_Point] = Can_rdata_t;//                 

                                if (g_cna_boot_ota.Variable.Can_Recive_Point++ > RX_BUFF_MAX_NUM)
                                {
                                    g_cna_boot_ota.Variable.Can_Recive_Point = 0;
                                }
                            }
                            else if (checkBox1.Checked == true) //监控模式
                            {
                                g_cna_boot_ota.Can_rdata[g_cna_boot_ota.Variable.Can_Recive_Point] = Can_rdata_t;//                 

                                if (g_cna_boot_ota.Variable.Can_Recive_Point++ > RX_BUFF_MAX_NUM)
                                {
                                    g_cna_boot_ota.Variable.Can_Recive_Point = 0;
                                }
                            }
                        }
                        g_cna_boot_ota.Variable.Can_Recive_cnt++;
                    }
                    Marshal.FreeHGlobal(pt);
                    
                    //=======================================================================================
                }
                else
                {
                    if (checkBox3.Checked == false && my_Can_Config.m_bOpen == 1 && /*(CheckRunTime(g_cna_boot_ota.Recive_Idle_Time) > 2)*/g_cna_boot_ota.Recive_count_old++ >= 10)//考虑在总线空闲后执行读取
                    {
                        g_cna_boot_ota.Recive_count_old = 0;
                        g_cna_boot_ota.Recive_OK_Flag = 1;

                        if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control == (ushort)Tree_List_enum.GENERAL_INFO)
                        {
                            if (checkBox1.Checked == false)
                                Thread.Sleep(300); //
                        }
                        else if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control == (ushort)Tree_List_enum.PARAMETER_INFO
                            || g_cna_boot_ota.Page_Control.Tree_Gridview_Control == (ushort)Tree_List_enum.DEVICE_INFO)
                        {
                            if (checkBox1.Checked == false)
                                Thread.Sleep(1000);
                        }
                        else if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control == (ushort)Tree_List_enum.HISTORY_FAULT_INFO)
                        {
                            if (checkBox1.Checked == false)
                                Thread.Sleep(300);
                        }
                        else if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control == (ushort)Tree_List_enum.MONITOR_INFO)
                        {
                            if (checkBox1.Checked == false)
                                Thread.Sleep(300);
                        }
                        else if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control == (ushort)Tree_List_enum.PACK_INFO)
                        {
                            if (checkBox1.Checked == false)
                                Thread.Sleep(300);
                        }
                        else
                        {
                            if (checkBox1.Checked == false)
                                Thread.Sleep(300); //
                        }
                        if (checkBox3.Checked == true)//升级状态下
                        {
                            //空闲监控
                            //Thread.Sleep(20); //空闲监控  
                        }
                        else if (checkBox1.Checked == true)//监控模式下
                        {
                           BMUStep++;
                           if (BMUStep > g_cna_boot_ota.Sub_addr)
                            {
                                BMUStep = 0;
                            }
                            g_cna_boot_ota.Page_Control.Tree_Gridview_Control = (ushort)Tree_List_enum.PACK_INFO;
                            g_cna_boot_ota.Base_addr = (ushort)(List_Base_Addr[(ushort)Tree_List_enum.PACK_INFO] );
                            g_cna_boot_ota.Reg_Address = (ushort)(0X0000 + g_cna_boot_ota.Base_addr + BMUStep * g_cna_boot_ota.PackOffset);
                            //g_cna_boot_ota.RW_RegNum = 74;
  
                            if (checkBox2.Checked == false)
                            {
                                Bat_Can_RW_Cmd(g_cna_boot_ota.Dev_Addr, CAN_FUN_CODE_READ, g_cna_boot_ota.Reg_Address, g_cna_boot_ota.RW_RegNum, null);
                                Thread.Sleep(300);
                            }
                        }
                        else
                        {
                            if (checkBox2.Checked == false)
                            {
                                if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control == (ushort)Tree_List_enum.PACK_INFO)
                                {
                                    g_cna_boot_ota.Reg_Address = (ushort)(0X0000 + g_cna_boot_ota.Base_addr + g_cna_boot_ota.Sub_addr * g_cna_boot_ota.PackOffset);
                                    Bat_Can_RW_Cmd(g_cna_boot_ota.Dev_Addr, CAN_FUN_CODE_READ, g_cna_boot_ota.Reg_Address, g_cna_boot_ota.RW_RegNum, null);
                                }
                                else
                                {
                                    Bat_Can_RW_Cmd(g_cna_boot_ota.Dev_Addr, CAN_FUN_CODE_READ, g_cna_boot_ota.Base_addr, g_cna_boot_ota.RW_RegNum, null);
                                }                              
                            
                            }
                               
                        }

                    }

                }

                //=====================================================================
                if (checkBox3.Checked==true && my_Can_Config.m_bOpen == 1 && g_cna_boot_ota.Can_Boot_state == 1)//升级状态
                {

                    Bms_Boot_Ota_process();//boot升级过程函数
                    Thread.Sleep(30); //
                }
                else
                {
                    g_cna_boot_ota.Can_Boot_Ota_Step = 0;//退出重新执行 //退出升级状态
                }
                //=====================================================================



                Thread.Sleep(10); //
            }
        }

        unsafe private void timer_rec_Tick(object sender, EventArgs e)
        {
            SysTime_1ms_Count++;
            //===============================================================
            RX_BUFF_MAX_NUM = (uint)(g_cna_boot_ota.RW_RegNum / 2) * 4;
            g_cna_boot_ota.Sub_addr = Convert.ToByte(comboBox3_packaddr.Text);

            if (comboBox1_BMS_Dev.Text == "BMS_16S_XH_High_Voltage")
            { g_cna_boot_ota.PackOffset = 0x100; }
            else { g_cna_boot_ota.PackOffset = 0x200; }
            if (Convert.ToByte(comboBox1.Text) != 0)
            {
                g_cna_boot_ota.Dev_Addr = Convert.ToByte(comboBox1.Text);   //暂时默认需要 正式需要用户输入
            }

            //if (Convert.ToByte(comboBox3.Text) != 0)
            { 
 
                     
            }
           
            label_Recivecount.Text = g_cna_boot_ota.Variable.Can_Recive_cnt.ToString();//接收计数
            label_Sendcount.Text = g_cna_boot_ota.Variable.Can_Send_cnt.ToString();//接收计数                                                                            //==============================================================
            if (checkBox3.Checked == true) //升级模式
            {
                //checkBox1.Checked = true;
                checkBox2.Checked = true;
                groupBox2.Visible = true;
                textBox1_recive.Visible = true;
            }
            else 
            {
                Bms_Can_Analysis_process();//30ms运行一次
                groupBox2.Visible = false;
                textBox1_recive.Visible = false;
                downloadButton.Text = "开始升级";
            }

        }
        VCI_CAN_OBJ[] SendBuff = new VCI_CAN_OBJ[128];//周立功科技

        // BMS can 升级过程函数
        unsafe private void Bms_Boot_Ota_process()
        {
            Byte[] rdata = new byte[8];
            if (downloadButton.Text != "正在下载")
            {
                return;
            }

            switch (g_cna_boot_ota.Can_Boot_Ota_Step)
            {
                case START_FRAME:
                    {
                        if (CheckRunTime(g_cna_boot_ota.Variable.Can_Send_timeout) > 10)//300ms 单次30ms
                        {
                            g_cna_boot_ota.Variable.Can_Recive_Point = 0;//清除     
                            g_cna_boot_ota.Variable.Can_Send_timeout = GetRunTime();
                            Boot_Tx_cmd_Frame(START_FRAME);//发送信息帧
                        }
                        if (g_cna_boot_ota.Variable.Can_Recive_Point == 1)//一问一答 超过1 都认为是异常 重新发送 超时退出
                        {
                            if (g_cna_boot_ota.Can_rdata[0].ID == Boot_id_Generate(g_cna_boot_ota.Dev_SN, g_cna_boot_ota.Dev_Addr, 0x06, CAN_DEV_TX_STATE, 0, START_FRAME))//校验接收ID是否合规
                            {
                                //产品编码 电芯类型    容量 串数  硬件版本 时间   序号
                                //  99       9         99   99      99     9999   99999
                                //回复帧数据包含内容为 设备ID 校验按照 ID规则进行校验合法性
                                for (int i = 0; i < 8; i++)// 使用循环将固定数组的内容复制到新数组
                                {
                                    unsafe
                                    {
                                        rdata[i] = g_cna_boot_ota.Can_rdata[0].Data[i];
                                    }
                                }
                                UInt64 Dev_ID = BitConverter.ToUInt64(rdata, 0);


                                //打印请求编号
                                Invoke((new Action(() =>
                                {//C# 3.0以后代替委托的新方法
                                    textBox1_recive.AppendText(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss:ffff") + "  响应设备ID :" + Dev_ID.ToString() + "\r\n");
                                })));

                                g_cna_boot_ota.Can_Boot_Ota_Step = INFO_FRAME;//切换到下一步
                            }
                            //错误帧
                        }
                        else
                        {


                        }

                        break;
                    }
                case INFO_FRAME:
                    {
                        if (CheckRunTime(g_cna_boot_ota.Variable.Can_Send_timeout) > 100)
                        {
                            g_cna_boot_ota.Variable.Can_Recive_Point = 0;//清除     
                            g_cna_boot_ota.Variable.Can_Send_timeout = GetRunTime(); //
                            Boot_Tx_cmd_Frame(INFO_FRAME);//发送信息帧
                        }
                        if (g_cna_boot_ota.Variable.Can_Recive_Point == 1)//一问一答 超过1 都认为是异常 重新发送 超时退出
                        {
                            if (g_cna_boot_ota.Can_rdata[0].ID == Boot_id_Generate(g_cna_boot_ota.Dev_SN, g_cna_boot_ota.Dev_Addr, 0x06, CAN_DEV_TX_STATE, 0, INFO_FRAME))//校验接收ID是否合规
                            {
                                //当前软件版本 4byte 校验
                                //随机数       1Byte
                                //预留         2Byte
                                //反馈状态     1Byte   
                                unsafe
                                {
                                    for (int i = 0; i < 8; i++)// 使用循环将固定数组的内容复制到新数组
                                    {
                                        rdata[i] = g_cna_boot_ota.Can_rdata[0].Data[i];
                                    }
                                    UInt32 CONST_SOFTWARE_VERSION = BitConverter.ToUInt32(rdata, 0);
                                    Byte rand_num = g_cna_boot_ota.Can_rdata[0].Data[4];
                                    Byte state = g_cna_boot_ota.Can_rdata[0].Data[7];




                                    UInt64 Dev_ID = BitConverter.ToUInt64(rdata, 0);

                                    string state_text = "可升级";
                                    if (state == 1)
                                    {
                                        state_text = "可升级";
                                    }
                                    else
                                    {
                                        state_text = "不可升级";
                                    }

                                    g_cna_boot_ota.Variable.Can_Recive_timeout = GetRunTime(); //更新时间

                                    //打印请求编号
                                    Invoke((new Action(() =>
                                    {//C# 3.0以后代替委托的新方法
                                        textBox1_recive.AppendText(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss:ffff") + "  响应设备当前软件版本 :" + CONST_SOFTWARE_VERSION.ToString() + "随机数 ：" + rand_num.ToString() + "设备状态反馈 ：" + state_text + "\r\n");
                                    })));

                                    g_cna_boot_ota.Variable.Can_Recive_Point = 0;//清除缓存指针       
                                    g_cna_boot_ota.Can_Boot_Ota_Step = DATA_FRAME;//切换到下一步
                                }
                            }
                        }

                        break;
                    }
                case DATA_FRAME:
                    {
                        if (g_cna_boot_ota.Variable.Can_Recive_Point == 1)//一问一答 超过1 都认为是异常 重新发送 超时退出
                        {
                            g_cna_boot_ota.Variable.Can_Recive_timeout = GetRunTime(); //更新时间
                            if (g_cna_boot_ota.Can_rdata[0].ID == Boot_id_Generate(g_cna_boot_ota.Dev_SN, g_cna_boot_ota.Dev_Addr, 0x06, CAN_DEV_TX_STATE, 0, DATA_FRAME))//校验接收ID是否合规
                            {
                                //设备ID低四字节 4byte 校验
                                //随机数         1Byte
                                //请求包号       3Byte
                                g_cna_boot_ota.Variable.Request_Pack_Data = g_cna_boot_ota.Can_rdata[0].Data[5];//当次请求数据包编号 //暂时只测试低字节 验证流程
                                UInt16 pack_data_num = g_cna_boot_ota.Can_rdata[0].Data[5];//包号需要处理三字节组合

                                //打印请求编号
                                Invoke((new Action(() =>
                                {//C# 3.0以后代替委托的新方法
                                    textBox1_recive.AppendText(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss:ffff") + "  请求数据包号:" + pack_data_num.ToString() + "\r\n");
                                })));


                                if (g_cna_boot_ota.Variable.Request_Pack_Data > 1000
                                    || g_cna_boot_ota.Variable.Request_Pack_Data > g_cna_boot_ota.File_Info.Max_kb)
                                {

                                    g_cna_boot_ota.Variable.Request_Pack_Data = g_cna_boot_ota.File_Info.Max_kb;//固定1000 进度条
                                                                                                                //请求信息错误注意处理
                                }

                                //进度条从1开始
                                NowDownloadProgressEvent((1000 * (g_cna_boot_ota.Variable.Request_Pack_Data + 1)) / (g_cna_boot_ota.File_Info.Max_kb));//升级进度条

                                uint txlen = 0;

                                for (int i = 0; i < 128; i++) //数据包封包
                                {
                                    g_cna_boot_ota.Can_tdata[i].SendType = 0;
                                    g_cna_boot_ota.Can_tdata[i].RemoteFlag = 0;
                                    g_cna_boot_ota.Can_tdata[i].ExternFlag = 1;
                                    g_cna_boot_ota.Can_tdata[i].DataLen = 8;//帧数据长度
                                    g_cna_boot_ota.Can_tdata[i].ID = Boot_id_Generate_1(g_cna_boot_ota.Dev_SN, g_cna_boot_ota.Dev_Addr, 0x06, CAN_PC_TX_STATE, 0, DATA_FRAME, (Byte)i);
                                    for (int j = 0; j < 8; j++)
                                    {
                                        //rdata[j] = g_cna_boot_ota.File_Info.File_Bin_Buff[g_cna_boot_ota.Variable.Request_Pack_Data * 1024 + i * 8 + j];//
                                        g_cna_boot_ota.Can_tdata[i].Data[j] = g_cna_boot_ota.File_Info.File_Bin_Buff[g_cna_boot_ota.Variable.Request_Pack_Data * 1024 + i * 8 + j];//
                                    }
                                    txlen = VCI_Transmit(my_Can_Config.m_devtype, my_Can_Config.m_devind, my_Can_Config.m_canind, ref g_cna_boot_ota.Can_tdata[i], 1);
                                    if (txlen == 0)
                                    {
                                        txlen = VCI_Transmit(my_Can_Config.m_devtype, my_Can_Config.m_devind, my_Can_Config.m_canind, ref g_cna_boot_ota.Can_tdata[i], 1);
                                        if (txlen == 0)
                                        {
                                            txlen = VCI_Transmit(my_Can_Config.m_devtype, my_Can_Config.m_devind, my_Can_Config.m_canind, ref g_cna_boot_ota.Can_tdata[i], 1);

                                            if (txlen == 0)
                                            {

                                                //打印请求编号
                                                Invoke((new Action(() =>
                                                {//C# 3.0以后代替委托的新方法
                                                    textBox1_recive.AppendText(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss:ffff") + "  回复数据包号:" + pack_data_num.ToString() + "失败" + "\r\n");
                                                })));
                                            }
                                        }
                                    }

                                    //Can_send_farm(g_cna_boot_ota.Can_tdata[i].ID, 8, rdata);                                   
                                    //Thread.Sleep(1); //
                                    Dalay_ms(1);
                                }
                                g_cna_boot_ota.Can_tdata[128].ID = Boot_id_Generate_1(g_cna_boot_ota.Dev_SN, g_cna_boot_ota.Dev_Addr, 0x06, CAN_PC_TX_STATE, 0, DATA_FRAME, 128);

                                byte[] newArray = new byte[1024];
                                Buffer.BlockCopy(g_cna_boot_ota.File_Info.File_Bin_Buff, (int)g_cna_boot_ota.Variable.Request_Pack_Data * 1024, newArray, 0, 1024);
                                UInt32 PackCrc32 = PY_CRC_32_M(newArray, 1024);
                                rdata[0] = 0xCF; rdata[1] = 0x00; rdata[2] = 0x00; rdata[3] = 0x00;
                                rdata[4] = (Byte)(PackCrc32 & 0xFF); rdata[5] = (Byte)((PackCrc32 >> 8) & 0xFF); rdata[6] = (Byte)((PackCrc32 >> 16) & 0xFF); rdata[7] = (Byte)((PackCrc32 >> 24) & 0xFF);
                                txlen = Can_send_farm(g_cna_boot_ota.Can_tdata[128].ID, 8, rdata);
                                if (txlen == 0)
                                {
                                    txlen = Can_send_farm(g_cna_boot_ota.Can_tdata[128].ID, 8, rdata);
                                }

                                if (g_cna_boot_ota.File_Info.Max_kb != 0 &&
                                    g_cna_boot_ota.Variable.Request_Pack_Data >= (g_cna_boot_ota.File_Info.Max_kb - 1))
                                {
                                    PackCrc32 = PY_CRC_32_M(g_cna_boot_ota.File_Info.File_Bin_Buff, (uint)g_cna_boot_ota.File_Info.file_size_byte);
                                    rdata[0] = 0xCF; rdata[1] = 0x01; rdata[2] = 0x00; rdata[3] = 0x00;
                                    rdata[4] = (Byte)(PackCrc32 & 0xFF); rdata[5] = (Byte)((PackCrc32 >> 8) & 0xFF); rdata[6] = (Byte)((PackCrc32 >> 16) & 0xFF); rdata[7] = (Byte)((PackCrc32 >> 24) & 0xFF);
                                    txlen = Can_send_farm(g_cna_boot_ota.Can_tdata[128].ID, 8, rdata);
                                    if (txlen == 0)
                                    {
                                        txlen = Can_send_farm(g_cna_boot_ota.Can_tdata[128].ID, 8, rdata);
                                    }
                                }

                                g_cna_boot_ota.Variable.Can_Recive_Point = 0;//清除缓存指针         
                                g_cna_boot_ota.Can_Boot_Ota_Step = DATA_FRAME;//切换到下一步
                            }
                            else//考虑通讯握手建立之后严格保证总线无其它设备占用发送数据影响升级数据 否则就增加数据包的信息帧增加校验码
                            {

                                if (g_cna_boot_ota.Can_rdata[0].ID == Boot_id_Generate(g_cna_boot_ota.Dev_SN, g_cna_boot_ota.Dev_Addr, 0x06, CAN_DEV_TX_STATE, 0, END_FRAME))//校验接收ID是否合规
                                {
                                    //设备ID低四字节 4byte 校验
                                    //随机数         1Byte
                                    //升级结果回复   3Byte

                                    //打印请求编号
                                    Invoke((new Action(() =>
                                    {//C# 3.0以后代替委托的新方法
                                        textBox1_recive.AppendText(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss:ffff") + "  升级结束:" + "\r\n");
                                    })));


                                    g_cna_boot_ota.Variable.Can_Recive_Point = 0;//清除缓存指针         
                                    g_cna_boot_ota.Can_Boot_Ota_Step = END_FRAME;//切换到下一步
                                }

                            }

                        }
                        else
                        {
                            //g_cna_boot_ota.Variable.Can_Recive_Point = 0;//清除缓存指针  
                            if (CheckRunTime(g_cna_boot_ota.Variable.Can_Recive_timeout) > 50)//超过9s未收到数据超时 
                            {
                                g_cna_boot_ota.Variable.Can_Recive_Point = 0;//清除缓存指针         
                                g_cna_boot_ota.Can_Boot_Ota_Step = END_FRAME;//切换到下一步
                                                                             //打印请求编号
                                Invoke((new Action(() =>
                                {//C# 3.0以后代替委托的新方法
                                    textBox1_recive.AppendText(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss:ffff") + "  升级超时:" + "\r\n");
                                })));
                                //downloadButton.Text = "升级超时";//升级完成
                            }


                        }

                        break;
                    }
                case END_FRAME:
                    {
                        if (g_cna_boot_ota.Variable.Can_Recive_Point == 1)//一问一答 超过1 都认为是异常 重新发送 超时退出
                        {
                            if (g_cna_boot_ota.Can_rdata[0].ID == Boot_id_Generate(g_cna_boot_ota.Dev_SN, g_cna_boot_ota.Dev_Addr, 0x06, CAN_DEV_TX_STATE, 0, END_FRAME))//校验接收ID是否合规
                            {
                                //设备ID低四字节 4byte 校验
                                //随机数         1Byte
                                //升级结果回复   3Byte
                                g_cna_boot_ota.Variable.Can_Recive_Point = 0;//清除缓存指针         
                                                                             //g_cna_boot_ota.Can_Boot_Ota_Step = 0;//

                                if (g_cna_boot_ota.Can_rdata[0].Data[0] == 0xCF)
                                {

                                    Invoke((new Action(() =>
                                    {//C# 3.0以后代替委托的新方法
                                        textBox1_recive.AppendText(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss:ffff") + "  升级完成:" + "\r\n");
                                    })));
                                    downloadButton.Text = "升级完成";//升级完成

                                }
                                else
                                {
                                    Invoke((new Action(() =>
                                    {//C# 3.0以后代替委托的新方法
                                        textBox1_recive.AppendText(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss:ffff") + "  升级失败,失败码：" + g_cna_boot_ota.Can_rdata[0].Data[0].ToString() + "请重启设备重新开始升级:" + "\r\n");
                                    })));
                                    downloadButton.Text = "升级失败";//升级完成

                                }
                            }
                        }


                        break;
                    }

                default:
                    {


                        break;
                    }
            }

        }


        //========================================================================
        private void Boot_Tx_cmd_Frame(Byte Cmd)
        {
            UInt16 CRC_Value = 0;
            //参数初始化
            g_cna_boot_ota.Dev_SN = 0x01;//根据设备类型改动暂时固定
            //g_cna_boot_ota.Dev_Addr = 0x01;   //暂时默认需要 正式需要用户输入
            g_cna_boot_ota.Fun_code = 0x06;   //Boot 模式识别码 固定
            g_cna_boot_ota.Data_status = CAN_PC_TX_STATE;//默认PC端发送
            g_cna_boot_ota.Frame_len = 0; //默认固定0
            g_cna_boot_ota.Boot_Code = Cmd;//默认第一帧标识符
            Array.Clear(g_cna_boot_ota.Data, 0, 8);//数组清零

            if (Cmd == START_FRAME)
            {
                g_cna_boot_ota.Data[0] = g_cna_boot_ota.Dev_Addr;//地址标识  1Byte
                g_cna_boot_ota.Data[1] = 0xCF;//识别标识  1Byte
                g_cna_boot_ota.Data[2] = 0x43;//识别标识  1Byte
                g_cna_boot_ota.Data[3] = 0x46;//识别标识  1Byte
                g_cna_boot_ota.Data[4] = 0x45;//识别标识  1Byte
                g_cna_boot_ota.Data[5] = 0x00;//预留字节  1Byte
                CRC_Value = CRC16(g_cna_boot_ota.Data, 6);
                g_cna_boot_ota.Data[7] = (Byte)(CRC_Value >> 8);//识别标识  1Byte       
                g_cna_boot_ota.Data[6] = (Byte)(CRC_Value & 0xFF);//识别标识  1Byte
            }
            else if (Cmd == INFO_FRAME)  //23101000
            {

                string fileName = System.IO.Path.GetFileName(path);

                char[] File_name = fileName.ToCharArray();

                g_cna_boot_ota.File_Info.file_size_byte &= 0xFFFFFF;

                //编译时间 文件0x400位置  12byte
                //硬件版本 文件0x40C位置  4byte
                //软件版本 文件0x410位置  4byte

                g_cna_boot_ota.File_Info.HARDWARE_VERSION = BitConverter.ToUInt32(g_cna_boot_ota.File_Info.File_Bin_Buff, 0x40C);
                g_cna_boot_ota.File_Info.SOFTWARE_VERSION = BitConverter.ToUInt32(g_cna_boot_ota.File_Info.File_Bin_Buff, 0x414);

                g_cna_boot_ota.Data[0] = g_cna_boot_ota.File_Info.File_Bin_Buff[0x414];//软件版本   4byte
                g_cna_boot_ota.Data[1] = g_cna_boot_ota.File_Info.File_Bin_Buff[0x415];
                g_cna_boot_ota.Data[2] = g_cna_boot_ota.File_Info.File_Bin_Buff[0x416];
                g_cna_boot_ota.Data[3] = g_cna_boot_ota.File_Info.File_Bin_Buff[0x417];
                g_cna_boot_ota.Data[4] = (byte)(g_cna_boot_ota.File_Info.file_size_byte & 0xFF);    //升级包大小 3Byte
                g_cna_boot_ota.Data[5] = (byte)(g_cna_boot_ota.File_Info.file_size_byte >> 8 & 0xFF); //升级包大小 3Byte
                g_cna_boot_ota.Data[6] = (byte)(g_cna_boot_ota.File_Info.file_size_byte >> 16 & 0xFF);//升级包大小 3Byte
                g_cna_boot_ota.Data[7] = 0x33;//预留默认   1Byte           

            }
            else if (Cmd == DATA_FRAME)
            {
                //File_Bin_Buff[0];

                //g_cna_boot_ota.Data[0] = 0x55;//设备ID    4Byte
                //g_cna_boot_ota.Data[2] = 0x44;//随机数    1Byte
                //g_cna_boot_ota.Data[3] = 0x33;//请求包号  3Byte

            }
            else if (Cmd == END_FRAME)
            {




            }
            else if (Cmd == STOP_JUMP)
            {
                g_cna_boot_ota.Data[0] = g_cna_boot_ota.Dev_Addr;//地址标识  1Byte
                g_cna_boot_ota.Data[1] = 0xCF;//识别标识  1Byte
                g_cna_boot_ota.Data[2] = 0x43;//识别标识  1Byte
                g_cna_boot_ota.Data[3] = 0x46;//识别标识  1Byte
                g_cna_boot_ota.Data[4] = 0x45;//识别标识  1Byte
                g_cna_boot_ota.Data[5] = 0x01;//预留字节  1Byte
                CRC_Value = CRC16(g_cna_boot_ota.Data, 6);
                g_cna_boot_ota.Data[7] = (Byte)(CRC_Value >> 8);//识别标识  1Byte       
                g_cna_boot_ota.Data[6] = (Byte)(CRC_Value & 0xFF);//识别标识  1Byte
            }
            else
            {


            }

            //命令数据封包
            g_cna_boot_ota.Can_Boot_ID = Boot_id_Generate(g_cna_boot_ota.Dev_SN, g_cna_boot_ota.Dev_Addr,
                g_cna_boot_ota.Fun_code, g_cna_boot_ota.Data_status, g_cna_boot_ota.Frame_len, g_cna_boot_ota.Boot_Code);
            Can_send_farm(g_cna_boot_ota.Can_Boot_ID, 8, g_cna_boot_ota.Data);
        }
        
        UInt16 Bat_Can_RW_Cmd(Byte Slave_Addr, Byte fun_code, UInt32 reg_addr, UInt16 Datanum, Byte[] Data)
        {
            UInt16 CRC_Value = 0;
            UInt16 state = 0; //0 正常 >=1错误
            UInt16 i = 0;//
            if ((Slave_Addr > 0x1F)//设备地址限制
            || (fun_code > 0xF)  //功能码限制
            || (Datanum > (255 * 8 + 8))//2048 +8字节 //读取单次长度不允许超限
            || (reg_addr > 0xFFFFFF))
            {
                state = 1;//参数违法
            }
            if (fun_code == CAN_FUN_CODE_WRITE
            && Datanum > 64)//限制单次写入长度为8帧 
            {
                state = 1;//参数违法
            }
            if (state != 0)//
            {
                return state;
            }
           

            //===================CAN ID信息加载==================================
            if (fun_code == CAN_FUN_CODE_WRITE)//写入执行    
            {
                Datanum -= 1;//0-7映射 1-8
                //参数初始化
                g_cna_boot_ota.Dev_SN = 0x01;//根据设备类型改动暂时固定             
                g_cna_boot_ota.Fun_code = fun_code;   //Boot 模式识别码 固定
                g_cna_boot_ota.Data_status = CAN_PC_TX_STATE;//默认PC端发送
                g_cna_boot_ota.Frame_len = (byte)Datanum; //帧长度 //***************************
                g_cna_boot_ota.Boot_Code = 0;//默认0
                Array.Clear(g_cna_boot_ota.Data, 0, 8);//数组清零

                //标识符 1 byte 默认 0xCF
                //data addr 3 byte reg_addr
                //data vale 1-4 byte

                g_cna_boot_ota.Data[0] = 0xCF;//固定
                g_cna_boot_ota.Data[1] = (byte)(reg_addr & 0xFF);//小端模式
                g_cna_boot_ota.Data[2] = (byte)((reg_addr >> 8) & 0xFF);
                g_cna_boot_ota.Data[3] = (byte)((reg_addr >> 16) & 0xFF);
                g_cna_boot_ota.Data[4] = Data[0];//小端模式
                g_cna_boot_ota.Data[5] = Data[1];
                g_cna_boot_ota.Data[6] = Data[2];
                g_cna_boot_ota.Data[7] = Data[3];

            }
            else if (fun_code == CAN_FUN_CODE_READ)//读取测试    
            {
                Datanum = (ushort)(Datanum * 2);
                //参数初始化
                g_cna_boot_ota.Dev_SN = 0x01;//根据设备类型改动暂时固定
                //g_cna_boot_ota.Dev_Addr = 0x01;   //暂时默认需要 正式需要用户输入
                g_cna_boot_ota.Fun_code = fun_code;   //Boot 模式识别码 固定
                g_cna_boot_ota.Data_status = CAN_PC_TX_STATE;//默认PC端发送
                g_cna_boot_ota.Frame_len = 0; //帧长度 //***************************
                g_cna_boot_ota.Boot_Code = 0;//默认 0
                Array.Clear(g_cna_boot_ota.Data, 0, 8);//数组清零

                //标识符 1 byte 默认 0xCF
                //data addr 3 byte  reg_addr
                //读取长度 2 byte
                //预留2 byte

                g_cna_boot_ota.Data[0] = 0xCF;//固定
                g_cna_boot_ota.Data[1] = (byte)(reg_addr & 0xFF);//小端模式
                g_cna_boot_ota.Data[2] = (byte)((reg_addr >> 8) & 0xFF);
                g_cna_boot_ota.Data[3] = (byte)((reg_addr >> 16) & 0xFF);
                g_cna_boot_ota.Data[4] = (Byte)(Datanum & 0xFF);
                g_cna_boot_ota.Data[5] = (Byte)((Datanum >> 8)&0xFF);
                g_cna_boot_ota.Data[6] = 0x00;
                g_cna_boot_ota.Data[7] = 0x00;



            }

            //命令数据封包
            g_cna_boot_ota.Can_Boot_ID = Boot_id_Generate(g_cna_boot_ota.Dev_SN, g_cna_boot_ota.Dev_Addr,
            g_cna_boot_ota.Fun_code, g_cna_boot_ota.Data_status, g_cna_boot_ota.Frame_len, g_cna_boot_ota.Boot_Code);
            Can_send_farm(g_cna_boot_ota.Can_Boot_ID, 8, g_cna_boot_ota.Data);

            g_cna_boot_ota.Variable.Can_Send_cnt++;
            

            return 0;
        }
        //========================================================================
        ushort[] Reg_buff = new ushort[1000];
        Byte[] RxByte =new byte[1024];     
        private void Bms_Can_Analysis_process()//30ms运行一次
        {           
            Byte DevAddr = 0;
            Byte DevAddr1 = 0;
            UInt32 count_t = 0;//单次最大解析数量
            UInt32 Rx_Point = 0;//指针
            UInt32 CanDataAddress = 0;//地址
            Byte[] rdata = new byte[8];//数据

        if (g_cna_boot_ota.Recive_OK_Flag == 1)
        {
            Array.Clear(BMS_log_Buff, 0, BMS_log_Buff.Length);//清空缓存数据

            if (checkBox1.Checked == true)
            {
                DevAddr1 = (byte)((1+g_cna_boot_ota.Reg_Address - 0x8000) /g_cna_boot_ota.PackOffset);
               // DevAddr1 = g_cna_boot_ota.Recive_id_Sorting.Dev_Addr;
                if(DevAddr1 == 0 || DevAddr1 > 8)
                {
                    DevAddr1 = 1;
                }
            }
                
            for (uint i = 0; i < 310; i++)
            {
                RxByte[i] = g_cna_boot_ota.Rx_buf[DevAddr1,i];
            }
             Buffer.BlockCopy(RxByte, 0, Reg_buff, 0, 310);
             Read_Updata(Reg_buff, g_cna_boot_ota.Reg_Address, g_cna_boot_ota.RW_RegNum, DevAddr1);
            if ((checkBox4.Checked == true)&& Convert.ToUInt64(BMS_log_Buff[0]) != 0 
            && (g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.GENERAL_INFO
            || g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.HISTORY_FAULT_INFO))//只记录总总体信息 
            {
                    if (checkBox1.Checked == true)
                        Bmsfile_log.ReadRecordProcess(BMS_log_Buff,0, DevAddr1);//数据记录写入 考虑重写此方法
                    else
                        Bmsfile_log.ReadRecordProcess(BMS_log_Buff, 1, DevAddr1);//数据记录写入 考虑重写此方法
                }
            g_cna_boot_ota.Recive_OK_Flag = 0;

            //g_cna_boot_ota.Variable.CircleToReadPointer = 0;
            //g_cna_boot_ota.Variable.Can_Recive_Point = 0;
        }
        while (g_cna_boot_ota.Variable.CircleToReadPointer != g_cna_boot_ota.Variable.Can_Recive_Point)//无新数据倍接收等待 如果解析速度跟不上接收速度存在丢帧概率
        {                  
            //====================================接收帧解析============================================================
            Rx_Point = g_cna_boot_ota.Variable.CircleToReadPointer;
            g_cna_boot_ota.Variable.CircleToReadPointer++;//递增
            if (g_cna_boot_ota.Variable.CircleToReadPointer >= RX_BUFF_MAX_NUM)   // 无论是否匹配，已读取数据指针++，但不要超出边界
            {
                g_cna_boot_ota.Variable.CircleToReadPointer = 0;
            }
            if (Can_id_Analysis(g_cna_boot_ota.Can_rdata[Rx_Point].ID) != 0x01)
            {
                g_cna_boot_ota.Can_rdata[Rx_Point].ID = 0;//清除ID 防止重复调用 或者可以考虑ID不为0即更新数据
                //清除无效帧
                return;
            }

            if (checkBox1.Checked == true)
            {
                    DevAddr=(byte)((g_cna_boot_ota.Reg_Address - 0x8000) / g_cna_boot_ota.PackOffset);
                   // DevAddr =g_cna_boot_ota.Recive_id.Dev_Addr;
                    if (DevAddr == 0 || DevAddr > 8)
                    {
                        DevAddr = 1;
                    }
            }
                   
            for (int i = 0; i < 8; i++)// 使用循环将固定数组的内容复制到新数组
            {
                unsafe
                {
                    rdata[i] = g_cna_boot_ota.Can_rdata[Rx_Point].Data[i];
                }
            }
            switch (g_cna_boot_ota.Recive_id.Fun_code)//功能码校验筛选
            {
                case CAN_FUN_CODE_IDLE: //空闲帧暂时不管可以执行 同步帧发送				
                    {

                        break;
                    }
                case CAN_FUN_CODE_READ: //从机的回复需要写到内存   //考虑 后续如果回复中包含
                    {
                        //v->Variable.RWDataLength = 4/*v->Variable.CanRx_ID.bit.CAN_Len+1*/;//此参数只有3bit 从0开始计数 所以+1
                        CanDataAddress = (UInt32)(((rdata[3] << 16) + (rdata[2] << 8) + rdata[1]) & 0xFFFFFF);
                        if (checkBox1.Checked == true)
                        {  CanDataAddress = 0x8000 + (CanDataAddress - 0x8000) % g_cna_boot_ota.PackOffset; }
                        if (CanDataAddress > 0x8000 && CanDataAddress <= 0x08F00)
                        {
                           CanDataAddress = 0x8000 + (CanDataAddress - 0x8000) % g_cna_boot_ota.PackOffset;
                        }
                            //v->Variable.RamDataAddress = BAT_CAN_DataBlocklookup(v, v->Variable.CanDataAddress);
                            if (rdata[0] != 0xCF) //读取标识符错误
                        {

                            break;//临时处理不执行写入直接退出 后续如果需要上报错误则 重新处理
                        }
                        else
                        {                              
                            for (UInt16 i = 0; i < 4; i++)//最多4个字节写入 最少一个字节写入 
                            {
                                //   g_cna_boot_ota.Recive_id.Dev_Addr - 1
                                if (CanDataAddress - g_cna_boot_ota.Base_addr < 1000 - 4)
                                {
                                g_cna_boot_ota.Rx_buf[DevAddr, CanDataAddress - g_cna_boot_ota.Base_addr + i]
                                        = rdata[4 + i];
                                }
                                //既然不能用指针那就定义一片内存空间 所有变量值顺序映射在此空间写入时按字节顺序写入 读取时按地址(数组下标)与类型转换                                                              
                            }
                        }
                        break;
                    }
                case CAN_FUN_CODE_WRITE://对主机进行写操作
                    {
                        /*
                        v->Variable.RWDataLength = v->Variable.CanRx_ID.bit.CAN_Len + 1;//此参数只有3bit 从0开始计数 所以+1
                        v->Variable.CanDataAddress = ((u32)(v->RxCircleBuffer[Rx_Point].Data[3] << 16) + (v->RxCircleBuffer[Rx_Point].Data[2] << 8) + v->RxCircleBuffer[Rx_Point].Data[1]) & 0xFFFFFF;

                        v->Variable.RamDataAddress = BAT_CAN_DataBlocklookup(v, v->Variable.CanDataAddress);//数据块寻找
                        if (v->RxCircleBuffer[Rx_Point].Data[0] != CAN_HEADER_CODE
                            || v->Variable.RamDataAddress == 0)//读取标识符错误			 
                        {
                            //错误
                            break;//临时处理不执行写入直接退出 后续如果需要上报错误则 重新处理
                        }
                        else
                        {
                            for (i = 0; i < v->Variable.RWDataLength; i++)//最多4个字节写入 最少一个字节写入 
                            {
                                *(v->Parameter.DataBlock[v->Variable.DataBlock].pBuffer + (v->Variable.CanDataAddress - v->Parameter.DataBlock[v->Variable.DataBlock].BlockStartAddress) + i)
                                    = v->RxCircleBuffer[Rx_Point].Data[4 + i];
                            }
                        }
                        */
                        break;

                    }
                case CAN_FUN_CODE_CONTROL_1:
                    {

                        break;
                    }

                case CAN_FUN_CODE_CONTROL_2:
                    {

                        break;
                    }

                case CAN_FUN_CODE_SYN:   //主机心跳同步帧 2s同步一次 从机定时更新部分时间基准 例如闪烁灯
                    {

                        break;
                    }

                case CAN_FUN_CODE_BOOT:
                    {

                        break;
                    }
                case CAN_FUN_CODE_COMM:
                    {
                        //规则BMS ID 从大到小 排序 主 从1....从n
                        //BMS id校验  按照BMS ID构成 去掉生产编号和生产时间 其它位应该与本身ID完全一致
                        //ID 高三字节需要校验  及产品 电芯 及容量 电芯串数保持一致
                        //暂时先这样 后续软件框架 完成后 宏定义 产品 电芯 容量 串数
                        break;
                    }
                default:
                    {
                        break;
                    }
            }
        }

      }


        /**
        * @brief  : Read_Updata
        * @param  ：Reg_buff 接收buff   Reg_Address寄存器起始地址 RW_RegNum 寄存器数量
        * @return ：无
        * @details：Modbus Rtu 读取过程函数
        **/
        private void Read_Updata(ushort[] Reg_buff, ushort Reg_Address, ushort RW_RegNum,Byte Dev_Addr) //区别于  MODBUS
        {
            UInt16 Cycle_count = 0;
            //UInt16 Cycle_num = 0;
            UInt16 Pointer = 0;//起始地址
            UInt16 Query_flag = 0;
            Int32 Bit_len = 0;
            Int32 Temp_Var = 0;
            String Data_type = null;
            UInt16 Buff_Pointer = 0;// 指针
            //UInt16 Bit_8_step = 0;
            // Object[] BMS_log_Buff2 = new Object[300];

            string Cell_name = "Value";
            if (checkBox1.Checked == true)
            {
                Dev_Addr=(byte)((Reg_Address - 0x8000) / g_cna_boot_ota.PackOffset + 1);
                Reg_Address = 0x8000;
                Cell_name = "Device" + Dev_Addr.ToString();
            }
            if (Reg_Address > 0x8000 && g_cna_boot_ota.Reg_Address <= 0x08F00)
            {
                Reg_Address = 0x8000;
            }

            //查找
            for (Cycle_count = 0; Cycle_count < Data_Info_List.Length; Cycle_count++)
            {
                if (Reg_Address - g_cna_boot_ota.Base_addr == Data_Info_List[Cycle_count].Reg_addr)//**********************************************************
                {
                    Query_flag = 1;//查询到位置
                    break;
                }
                Pointer++;
            }

            if (Query_flag == 1)//
            {
                Bit_len = RW_RegNum * 8 * 2;//计算读取的总位长

                while (Buff_Pointer < RW_RegNum - 1)
                {
                    object Object_variable = null;
                    Temp_Var += Data_Info_List[Cycle_count].Bit_len;//获取数据长度

                    try
                    {
                        Object_variable = Activator.CreateInstance(Get_element_Type(Data_Info_List[Cycle_count].Data_type));
                    }
                    catch (Exception ex)
                    {
                        Console.WriteLine(ex);
                    }

                    try
                    {

                   
                    Data_type = Data_Info_List[Cycle_count].Data_type;
                    if (Data_type == "INT64")
                    {
                        Object_variable = ((Int64)Reg_buff[Buff_Pointer] << 48) | ((Int64)Reg_buff[Buff_Pointer + 1] << 32) | ((Int64)Reg_buff[Buff_Pointer + 2] << 16) | Reg_buff[Buff_Pointer + 3];
                        Int64 Parsing_value = (Int64)Object_variable;
                        Buff_Pointer += 4;
                        dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Parsing_value;
                        string Parsing_value1 = Parsing_value.ToString();
                        BMS_log_Buff[Cycle_count] = Parsing_value1;
                        BMS_log_Buff[Cycle_count] = Parsing_value1;

                    }
                    else if (Data_type == "UINT64")
                    {
                        // Buffer.BlockCopy(Reg_buff, Buff_Pointer, &(UInt64)Object_variable, 0,1 * 2);

                        Object_variable = ((UInt64)Reg_buff[Buff_Pointer + 3] << 48) | ((UInt64)Reg_buff[Buff_Pointer + 2] << 32) | ((UInt64)Reg_buff[Buff_Pointer + 1] << 16) | Reg_buff[Buff_Pointer];
                        UInt64 Parsing_value = (UInt64)Object_variable;                      
                        Buff_Pointer += 4;
                        dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Parsing_value;
                        string Parsing_value1 = Parsing_value.ToString();
                        BMS_log_Buff[Cycle_count] = Parsing_value1;
                    }
                    else if (Data_type == "INT32")
                    {
                        Object_variable = (((Int32)Reg_buff[Buff_Pointer + 1]) << 16) + Reg_buff[Buff_Pointer];//实际容量
                        Int32 Parsing_value = (Int32)Object_variable;
                        Buff_Pointer += 2;

                        dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Parsing_value;
                        BMS_log_Buff[Cycle_count] = Parsing_value;
                    }
                    else if (Data_type == "UINT32")
                    {
                        Object_variable = (((UInt32)Reg_buff[Buff_Pointer + 1]) << 16) + Reg_buff[Buff_Pointer];//实际容量
                        UInt32 Parsing_value = (UInt32)Object_variable;
                        Buff_Pointer += 2;



                        /*if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control == (ushort)Tree_List_enum.HISTORY_FAULT_INFO
                            || g_cna_boot_ota.Page_Control.Tree_Gridview_Control == (ushort)Tree_List_enum.FAULT_COUNT_INFO)
                        {
                                UInt32 Fault_Systemtime = Parsing_value&0xFFFFFF;
                                Byte FaultCode = (Byte)(Parsing_value >> 24);
                                dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Fault_Systemtime.ToString()+": "+ FaultCode.ToString();

                        }
                        else*/ 
                        { dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Parsing_value; }
                         
                         BMS_log_Buff[Cycle_count] = Parsing_value;
                    }
                    else if (Data_type == "INT16")
                    {
                        Object_variable = (Int16)Reg_buff[Buff_Pointer];//实际容量
                        Int16 Parsing_value = (Int16)Object_variable;
                        Buff_Pointer += 1;
                        dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Parsing_value;
                        BMS_log_Buff[Cycle_count] = Parsing_value;

                    }
                    else if (Data_type == "UINT16")
                    {
                        Object_variable = (UInt16)Reg_buff[Buff_Pointer];//实际容量

                        UInt16 Parsing_value = (UInt16)Object_variable;
                        dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Parsing_value;
                        Buff_Pointer += 1;
                        BMS_log_Buff[Cycle_count] = Parsing_value;
                    }
                    else if (Data_type == "INT8")
                    {
                        if ((Temp_Var / 8) % 2 == 0)//偶数
                        {
                            Object_variable = (SByte)(Reg_buff[Buff_Pointer] >> 8);
                            SByte Parsing_value = (SByte)Object_variable;
                            dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Parsing_value;
                            Buff_Pointer += 1;
                            BMS_log_Buff[Cycle_count] = Parsing_value;
                        }
                        else
                        {
                            Object_variable = (SByte)(Reg_buff[Buff_Pointer] & 0Xff);
                            SByte Parsing_value = (SByte)Object_variable;
                            dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Parsing_value;
                            BMS_log_Buff[Cycle_count] = Parsing_value;
                        }

                    }
                    else if (Data_type == "UINT8")
                    {
                        if ((Temp_Var / 8) % 2 == 0)//偶数
                        {
                            Object_variable = (Byte)(Reg_buff[Buff_Pointer] >> 8);
                            Byte Parsing_value = (Byte)Object_variable;
                            dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Parsing_value;
                            Buff_Pointer += 1;
                            BMS_log_Buff[Cycle_count] = Parsing_value;
                        }
                        else
                        {
                            Object_variable = (Byte)(Reg_buff[Buff_Pointer] & 0Xff);
                            Byte Parsing_value = (Byte)Object_variable;
                            dataGridView1.Rows[Cycle_count].Cells[Cell_name].Value = Parsing_value;
                            BMS_log_Buff[Cycle_count] = Parsing_value;
                        }

                    }
                    Cycle_count++;

                    }
                    catch (Exception ex)
                    {
                        Console.WriteLine(ex);
                    }
                }

            }
            Query_flag = 0;
        }


        private void button_StopCAN_Click(object sender, EventArgs e)
        {
            if (my_Can_Config.m_bOpen == 0)
                return;

            if (my_Can_Config.m_devtype == GC_USBCAN)
            {
                CloseDevice(1, my_Can_Config.m_devind);
            }
            else
            {
                VCI_CloseDevice(my_Can_Config.m_devtype, my_Can_Config.m_devind);
            }

            VCI_ResetCAN(my_Can_Config.m_devtype, my_Can_Config.m_devind, my_Can_Config.m_canind);

            ResetCAN(1, 0, 0);
        }



        /**
        * @brief  : Can_send_farm
        * @param  ：无
        * @return ：无
        * @details：CAN 发送函数 固定发送扩展  数据帧
        **/
        private uint Can_send_farm(UInt32 id, byte dlc, byte[] data)
        {
            if (my_Can_Config.m_bOpen == 0)
                return 0;

            int num = 1;//发送数量
            VCI_CAN_OBJ[] TXBUFF = new VCI_CAN_OBJ[num]; //广成科技           
            VCI_CAN_OBJ[] sendobj = new VCI_CAN_OBJ[num];//周立功科技
            {
                sendobj[0].SendType = 0;
                sendobj[0].RemoteFlag = 0;
                sendobj[0].ExternFlag = 1;
                sendobj[0].ID = id;
                sendobj[0].DataLen = dlc;//帧数据长度
                unsafe//不安全代码
                {
                    sendobj[0].Data[0] = data[0];
                    sendobj[0].Data[1] = data[1];
                    sendobj[0].Data[2] = data[2];
                    sendobj[0].Data[3] = data[3];
                    sendobj[0].Data[4] = data[4];
                    sendobj[0].Data[5] = data[5];
                    sendobj[0].Data[6] = data[6];
                    sendobj[0].Data[7] = data[7];
                }

            }
            if (my_Can_Config.m_devtype != GC_USBCAN)
            {
                return VCI_Transmit(my_Can_Config.m_devtype, my_Can_Config.m_devind, my_Can_Config.m_canind, ref sendobj[0], (uint)num);
            }
            else
            {
                TXBUFF[0].SendType = 0;
                TXBUFF[0].RemoteFlag = 0;
                TXBUFF[0].ExternFlag = 1;
                TXBUFF[0].ID = id;
                TXBUFF[0].DataLen = dlc;//帧数据长度
                                        //TXBUFF[0].Data = new byte[8];
                unsafe//不安全代码
                { 
                TXBUFF[0].Data[0] = data[0];
                TXBUFF[0].Data[1] = data[1];
                TXBUFF[0].Data[2] = data[2];
                TXBUFF[0].Data[3] = data[3];
                TXBUFF[0].Data[4] = data[4];
                TXBUFF[0].Data[5] = data[5];
                TXBUFF[0].Data[6] = data[6];
                TXBUFF[0].Data[7] = data[7];
                }

                return (uint)Transmit(1, 0, 0, TXBUFF, (ushort)1);
            }

        }
        //===========================================================================================================================

        UInt32 GetRunTime()
        {
            UInt32 runtime;

            //__disable_irq();  	/* 关中断 */

            runtime = SysTime_1ms_Count; /* 这个变量在Systick中断中被改写，因此需要关中断进行保护 */

            //__enable_irq();  		/* 开中断 */

            return runtime;
        }
        UInt32 CheckRunTime(UInt32 _LastTime)
        {
            UInt32 now_time;
            UInt32 time_diff;
            now_time = SysTime_1ms_Count;    /* 这个变量在Systick中断中被改写，因此需要关中断进行保护 */
            if (now_time >= _LastTime)
            {
                time_diff = now_time - _LastTime;
            }
            else
            {
                time_diff = 0xFFFFFFFF - _LastTime + now_time;
            }

            return time_diff;
        }
        UInt16 CRC16(Byte[] data, int length)
        {
            UInt16 i = 0, j = 0;
            //unsigned char hi=0,lo=0;
            UInt16 crc = 0;
            int len = length;
            if (len > 0)
            {
                crc = 0xFFFF;

                for (i = 0; i < len; i++)
                {
                    crc = (UInt16)(crc ^ (data[i]));
                    for (j = 0; j < 8; j++)
                    {
                        crc = (crc & 1) != 0 ? (UInt16)((crc >> 1) ^ 0xA001) : (UInt16)(crc >> 1);
                    }
                }
                //hi = (uint8_t)((crc & 0xFF00) >> 8);  //高位置
                //lo = (uint8_t)(crc & 0x00FF);         //低位置

                return crc;
            }
            return 0;
        }
        UInt32 PY_CRC_32_M(Byte[] di, UInt32 len)
        {
            UInt32 crc_poly = 0xEDB88320;  //Inversion bit sequence of 0x04C11DB7
            UInt32 data_t = 0xFFFFFFFF; //initial value

            for (UInt32 i = 0; i < len; i++)
            {
                data_t ^= di[i];
                for (UInt32 j = 8; j > 0; --j)
                {
                    data_t = (data_t >> 1) ^ ((data_t & 1)!=0 ? crc_poly : 0);
                }
            }
            return data_t ^ 0xFFFFFFFF;
        }

        /**
        * @brief  : Get_element_Type
        * @param  ：无
        * @return ：无
        * @details：获取数据类型
        **/
        private Type Get_element_Type(string Data_type)
        {
            Type type = null;
            if (Data_type == "INT64")
            {
                type = typeof(Int64);
            }
            else if (Data_type == "UINT64")
            {
                type = typeof(UInt64);
            }
            else if (Data_type == "INT32")
            {
                type = typeof(Int32);
            }
            else if (Data_type == "UINT32")
            {
                type = typeof(UInt32);
            }
            else if (Data_type == "INT16")
            {
                type = typeof(Int16);
            }
            else if (Data_type == "UINT16")
            {
                type = typeof(UInt16);
            }
            else if (Data_type == "INT8")
            {
                type = typeof(sbyte);
            }
            else if (Data_type == "UINT8")
            {
                type = typeof(Byte);
            }

            return type;
        }
        /// <字节数组转16进制字符串>
        /// <param name="bytes"></param>
        /// <returns> String 16进制显示形式</returns>
        public static string byteToHexStr(byte[] bytes)
        {
            string returnStr = "";
            try
            {
                if (bytes != null)
                {
                    for (int i = 0; i < bytes.Length; i++)
                    {
                        returnStr += bytes[i].ToString("X2");
                        returnStr += " ";//两个16进制用空格隔开,方便看数据
                    }
                }
                return returnStr;
            }
            catch (Exception)
            {
                return returnStr;
            }
        }

        static string ByteArrayToHexString(byte[] byteArray)
        {
            // 使用 StringBuilder 构建结果
            var sb = new System.Text.StringBuilder(byteArray.Length * 2);

            // 将每个字节转换成两位的16进制表示
            foreach (byte b in byteArray)
            {
                sb.AppendFormat("{0:X2}", b);
            }

            return sb.ToString();
        }
        


        /**
         * @brief  : ParameterInitGridview
         * @param  ：无
         * @return ：无
         * @details：初始化参数表
         **/
        private void ParameterInitGridview(ushort page_flag)//BMS_communication_table  Record
        {
            UInt16 Cycle_count = 0;
            //实例化一个datatable用来存储数据
            DataTable MyDataTable = new DataTable();//
            System.IO.FileStream fs = null;
            if (page_flag == (ushort)Tree_List_enum.GENERAL_INFO) //防止频繁刷新导致卡顿
                fs = new System.IO.FileStream(@".\ConfigTable\\DeviceBasicData.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
            else if (page_flag == (ushort)Tree_List_enum.PARAMETER_INFO) //防止频繁刷新导致卡顿
                fs = new System.IO.FileStream(@".\ConfigTable\\Parameter.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
            else if (page_flag == (ushort)Tree_List_enum.RECORD_INFO) //防止频繁刷新导致卡顿
                fs = new System.IO.FileStream(@".\ConfigTable\\Record.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
            else if (page_flag == (ushort)Tree_List_enum.HISTORY_FAULT_INFO) //防止频繁刷新导致卡顿
                fs = new System.IO.FileStream(@".\ConfigTable\\ActionHistory.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
            else if (page_flag == (ushort)Tree_List_enum.CLUSTER_INFO) //防止频繁刷新导致卡顿
                fs = new System.IO.FileStream(@".\ConfigTable\\ClusterData.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
            else if (page_flag == (ushort)Tree_List_enum.MONITOR_INFO || page_flag == (ushort)Tree_List_enum.MONITOR_INFO) //防止频繁刷新导致卡顿
                fs = new System.IO.FileStream(@".\ConfigTable\\Monitor.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
            else if (page_flag == (ushort)Tree_List_enum.PACK_INFO || page_flag == (ushort)Tree_List_enum.PACK_INFO) //防止频繁刷新导致卡顿
                if (comboBox1_BMS_Dev.Text == "BMS_16S_XH_High_Voltage")
                fs = new System.IO.FileStream(@".\ConfigTable\\BMUSampData16s.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
                else
                fs = new System.IO.FileStream(@".\ConfigTable\\BMUSampData.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
            else if (page_flag == (ushort)Tree_List_enum.DEVICE_INFO || page_flag == (ushort)Tree_List_enum.DEVICE_INFO) //防止频繁刷新导致卡顿
                fs = new System.IO.FileStream(@".\ConfigTable\\DeviceInfo.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
            else
            {
                page_flag = (ushort)Tree_List_enum.GENERAL_INFO;
                fs = new System.IO.FileStream(@".\ConfigTable\\DeviceBasicData.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
            }
            g_cna_boot_ota.Page_Control.Page_Gridview_ID = page_flag;

            System.IO.StreamReader sr = new System.IO.StreamReader(fs, Encoding.GetEncoding("gb2312")); //初始化为读取 fs 所表示的文件流对象的流读取器
            Data_Info_Def Data_Info;
            string tempText = "";
            bool isFirst = true;
            ushort Reg_Num = 0;

            while ((tempText = sr.ReadLine()) != null)
            {
                string[] FileRow_list = tempText.Split(new char[] { ',' }, StringSplitOptions.RemoveEmptyEntries);

                //一般第一行为标题，所以取出来作为标头
                if (isFirst)
                {
                    //MyDataTable.Columns.Add("一级菜单");
                    MyDataTable.Columns.Add("Name");
                    MyDataTable.Columns.Add("Address");
                    MyDataTable.Columns.Add("Value");
                    MyDataTable.Columns.Add("Unit");
                    isFirst = false;
                }
                else//行列信息
                {
                    DataRow Row_list = MyDataTable.NewRow();

                    Data_Info.Reg_addr = Convert.ToUInt16(FileRow_list[(int)Cvs_List_ID.ADDRESS]);
                    Data_Info.Start_bit = Convert.ToByte(FileRow_list[(int)Cvs_List_ID.START_BIT]);
                    Data_Info.Bit_len = Convert.ToByte(FileRow_list[(int)Cvs_List_ID.BIT_LENGHT]);
                    Data_Info.Data_type = FileRow_list[(int)Cvs_List_ID.DATA__TYPE];
                    Data_Info.Data_name = FileRow_list[(int)Cvs_List_ID.NAME1_0];
                    Data_Info.Reg_Max = Convert.ToInt32(FileRow_list[(int)Cvs_List_ID.MAX]);
                    Data_Info.Reg_Min = Convert.ToInt32(FileRow_list[(int)Cvs_List_ID.MIN]);
                    Data_Info.Base_Reg_addr = Convert.ToUInt16(FileRow_list[(int)Cvs_List_ID.BASE]);

                    Row_list[0] = FileRow_list[(int)Cvs_List_ID.NAME1_0]; //Name
                    Row_list[1] = FileRow_list[(int)Cvs_List_ID.ADDRESS]; //地址
                    Row_list[2] = 0; //值
                    Row_list[3] = FileRow_list[(int)Cvs_List_ID.UNIT];//Unit

                    if (Cycle_count < Data_Info_List.Length)
                    {
                        Data_Info_List[Cycle_count].Reg_addr = Data_Info.Reg_addr;
                        Data_Info_List[Cycle_count].Start_bit = Data_Info.Start_bit;
                        Data_Info_List[Cycle_count].Bit_len = Data_Info.Bit_len;
                        Data_Info_List[Cycle_count].Data_type = Data_Info.Data_type;
                        Data_Info_List[Cycle_count].Data_name = Data_Info.Data_name;
                        Data_Info_List[Cycle_count].Reg_Max = Data_Info.Reg_Max;
                        Data_Info_List[Cycle_count].Reg_Min = Data_Info.Reg_Min;
                        Data_Info_List[Cycle_count].Base_Reg_addr = Data_Info.Base_Reg_addr;

                    }
                    Cycle_count++;

                    Reg_Num = Data_Info.Reg_addr;
                    MyDataTable.Rows.Add(Row_list);
                }
            }
            //Data_Info.Reg_addr 读取长度自动获取
            g_cna_boot_ota.RW_RegNum = (ushort)Reg_Num;
            if (Data_Info_List[Cycle_count - 1].Data_type == "UINT32"
              || Data_Info_List[Cycle_count - 1].Data_type == "INT32")
            {
                g_cna_boot_ota.RW_RegNum += 2; //从0 开始补1个
            }
            else if (Data_Info_List[Cycle_count - 1].Data_type == "UINT16"
                  || Data_Info_List[Cycle_count - 1].Data_type == "INT16")
            {
                g_cna_boot_ota.RW_RegNum += 1; //从0 开始补1个
            }
            try
            {
                dataGridView1.DataSource = MyDataTable;  //展示到页面

            }
            catch (Exception ex)
            {
                Console.WriteLine("异常！！！" + ex);

            }


            sr.Close();
            fs.Close();

        }
        /**
         * @brief  : dataGridView1_CellContentDoubleClick
         * @param  ：object sender, ModbusTransportEventArgs e
         * @return ：无
         * @details：dataGridView1双击回调函数
         **/
        private void dataGridView1_CellContentDoubleClick(object sender, DataGridViewCellEventArgs e)//单元格双击事件
        {
            string statebuff_str = "0";
            Byte State_Point = 0;
            label_Data_name.Text = "";
            label_Max_Min_Value.Text = "";
            textBox_Updata_value.Text = "";
            g_cna_boot_ota.Row_Index = 0xFFFFFF;//或者设置指针
            // Make sure the user clicked a cell, not a column or row header
            if (g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.GENERAL_INFO
              /*|| g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.MONITOR_INFO*/
              || g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.SYSTEM_INFO
              || g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.HISTORY_FAULT_INFO
              || g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.CLUSTER_INFO
               )
            {

                if (g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.HISTORY_FAULT_INFO
                 && (e.ColumnIndex == 2))//状态解析
                {
                  
                }
                if (g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.CLUSTER_INFO
                 && (e.RowIndex == 9))//状态解析
                {

                }
                if (g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.GENERAL_INFO
                    && ((e.RowIndex >= 19 && e.RowIndex <= 30)/*&&e.ColumnIndex == 0*/))//状态解析
                {
                    UInt32 Temp_t = 0;
                    try
                    {Temp_t = Convert.ToUInt32(dataGridView1.Rows[e.RowIndex].Cells[2].Value);}//获取表格内数据                               
                    catch (Exception ex)
                    {Temp_t = 0; }

                    if (Data_Info_List[e.RowIndex].Data_name == "InputStatus0")
                    {
                        statebuff_str = "KEY_MCU:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "PRECHARGE_FB:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "KM_H_FB:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "KM_L_FB:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "CURRENT_FB:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "ALARM:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "RELOAD:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "STDIN0:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "STDIN1:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                        + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n";

                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "InputStatus1")
                    { 
                    
                    
                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "OutputStatus0")
                    {
                        
                        statebuff_str = "SYS_PWR_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "CONTACTOR_H_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "CONTACTOR_L_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "CONTACTOR_L_FB_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "H_PE_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "L_PE_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "BUZZER_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "PRECHARGE_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "CURRENT_LIMT_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "LED_SYS:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "LED2_SYS:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "LED_FAULT:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "WIFI_RELOAD:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "WIFI_RESET:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "STDOUT1_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "STDOUT2_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "STDOUT3_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "STDOUT4_KEY_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "STDOUT5_KEY_EN:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n"
                            + "rsvd:" + ((Byte)((Temp_t >> State_Point++) & 0x01)).ToString() + "\r\n";           

                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "OutputStatus1")
                    {


                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "SystemStatus0")
                    {


                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "SystemStatus1")
                    {


                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "ControlStatus0")
                    {


                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "ControlStatus1")
                    {


                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "FaultStatus0")
                    {


                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "FaultStatus1")
                    {


                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "FaultStatus2")
                    {


                    }
                    else if (Data_Info_List[e.RowIndex].Data_name == "FaultStatus3")
                    {


                    }

                    MessageBox.Show("名称:"+Data_Info_List[e.RowIndex].Data_name +"\r\n"
                    + statebuff_str);


                }

                    return;//此页面无需进行参数修改设置          
            }


            if (e.RowIndex >= 0 && e.ColumnIndex == 0) //筛选点击位置为 数据值列
            {
                label_Data_name.Text = Data_Info_List[e.RowIndex].Data_name;
                label_Max_Min_Value.Text = Convert.ToString(Data_Info_List[e.RowIndex].Reg_Max) + "~" + Convert.ToString(Data_Info_List[e.RowIndex].Reg_Min);

                textBox_Updata_value.Text = Convert.ToString(dataGridView1.Rows[e.RowIndex].Cells[e.ColumnIndex+2].Value);//获取表格内数据

                g_cna_boot_ota.Row_Index = e.RowIndex;//或者设置指针

                groupBox_Data_set.Visible = true;//显示设置窗口
                //================弹窗=====================================
                //SetChildWinForm SetChildWinForm = new SetChildWinForm();//弹出子窗口
                //SetChildWinForm.ShowDialog();
            }

        }
        private void button_Setcancel_Click(object sender, EventArgs e)
        {
            g_cna_boot_ota.RW_Enable = 0;

            groupBox_Data_set.Visible = false;
        }
        /**
         * @brief  : button_Set_Click
         * @param  ：object sender, EventArgs e
         * @return ：无
         * @details：参数设置界面确定按钮回调函数
         **/
        private void button_Set_Click(object sender, EventArgs e)
        {
            ushort str = 0;
            Object Write_data = 0;
            if (g_cna_boot_ota.Row_Index != 0xFFFFFF && textBox_Updata_value.Text != null)
            {
                //g_Modbus_Rtu.RW_Enable = 1;
                //g_Modbus_Rtu.Slave_ID = 0xFF;
                //g_cna_boot_ota.RW_Code = 0x10;
                //g_cna_boot_ota.Reg_Address = (ushort)(Data_Info_List[g_cna_boot_ota.Row_Index].Reg_addr + g_cna_boot_ota.Base_addr);
                //g_cna_boot_ota.RW_RegNum = 0x01;
                Array.Clear(g_cna_boot_ota.T_Buff,0,g_cna_boot_ota.T_Buff.Length);
                g_cna_boot_ota.SetReg_Address = (ushort)(Data_Info_List[g_cna_boot_ota.Row_Index].Reg_addr*2 +(Data_Info_List[g_cna_boot_ota.Row_Index].Start_bit / 8) + g_cna_boot_ota.Base_addr); ;//基地址加偏移地址等于当前地址          
                
                try
                {
                    string Data_type = Data_Info_List[g_cna_boot_ota.Row_Index].Data_type;
                    if (Data_type == "INT64")
                    {
                        g_cna_boot_ota.SetRW_ByteNum = 0x08;
                        Write_data = Convert.ToInt64(textBox_Updata_value.Text);
                        byte[] bytes = BitConverter.GetBytes((Int64)Write_data);

                        for (int i = 0; i < g_cna_boot_ota.SetRW_ByteNum; i++)
                        {
                            g_cna_boot_ota.T_Buff[i] = bytes[i];
                        }
                        
                    }
                    else if (Data_type == "UINT64")
                    {
                        g_cna_boot_ota.SetRW_ByteNum = 0x08;
                        Write_data = Convert.ToUInt64(textBox_Updata_value.Text);
                        byte[] bytes = BitConverter.GetBytes((UInt64)Write_data);

                        for (int i = 0; i < g_cna_boot_ota.SetRW_ByteNum; i++)
                        {
                            g_cna_boot_ota.T_Buff[i] = bytes[i];
                        }
                        if (g_cna_boot_ota.Page_Control.Page_Gridview_ID == (ushort)Tree_List_enum.PARAMETER_INFO)//参数列表 UINT64 写入BMS ID 需要改写 基地址
                        {                         
                            g_cna_boot_ota.SetReg_Address = 0x5000;//BMS ID修改地址
                        }
                       
                    }
                    else if (Data_type == "INT32")
                    {
                        g_cna_boot_ota.SetRW_ByteNum = 0x04;
                        Write_data = Convert.ToInt32(textBox_Updata_value.Text);
                        byte[] bytes = BitConverter.GetBytes((Int32)Write_data);

                        for (int i = 0; i < g_cna_boot_ota.SetRW_ByteNum; i++)
                        {
                            g_cna_boot_ota.T_Buff[i] = bytes[i];
                        }
                       

                    }
                    else if (Data_type == "UINT32")
                    {
                        g_cna_boot_ota.SetRW_ByteNum = 0x04;
                        Write_data = Convert.ToUInt32(textBox_Updata_value.Text);
                        byte[] bytes = BitConverter.GetBytes((UInt32)Write_data);

                        for (int i = 0; i < g_cna_boot_ota.SetRW_ByteNum; i++)
                        {
                            g_cna_boot_ota.T_Buff[i] = bytes[i];
                        }
                        

                    }
                    else if (Data_type == "INT16")
                    {
                        g_cna_boot_ota.SetRW_ByteNum = 0x02;
                        Write_data = Convert.ToInt16(textBox_Updata_value.Text);
                        byte[] bytes = BitConverter.GetBytes((Int16)Write_data);

                        for (int i = 0; i < g_cna_boot_ota.SetRW_ByteNum; i++)
                        {
                            g_cna_boot_ota.T_Buff[i] = bytes[i];
                        }
                        

                    }
                    else if (Data_type == "UINT16")
                    {
                        g_cna_boot_ota.SetRW_ByteNum = 0x02;
                        Write_data = Convert.ToUInt16(textBox_Updata_value.Text);
                        byte[] bytes = BitConverter.GetBytes((UInt16)Write_data);

                        for (int i = 0; i < g_cna_boot_ota.SetRW_ByteNum; i++)
                        {
                            g_cna_boot_ota.T_Buff[i] = bytes[i];
                        }
                        
                    }
                    else if (Data_type == "INT8")
                    {
                        g_cna_boot_ota.SetRW_ByteNum = 0x01;
                        Write_data = Convert.ToByte(textBox_Updata_value.Text);
                        byte[] bytes = BitConverter.GetBytes((Byte)Write_data);

                       // for (int i = 0; i < g_cna_boot_ota.SetRW_ByteNum; i++)
                        {
                            g_cna_boot_ota.T_Buff[0] = bytes[0];
                        }
                    }
                    else if (Data_type == "UINT8")
                    {
                        g_cna_boot_ota.SetRW_ByteNum = 0x01;
                        Write_data = Convert.ToByte(textBox_Updata_value.Text);
                        byte[] bytes = BitConverter.GetBytes((Byte)Write_data);

                        // for (int i = 0; i < g_cna_boot_ota.SetRW_ByteNum; i++)
                        {
                            g_cna_boot_ota.T_Buff[0] = bytes[0];
                        }
                    }

                    if (/*g_cna_boot_ota.SetRW_ByteNum%2==0 && */g_cna_boot_ota.SetRW_ByteNum<=8)
                    {
                        if (g_cna_boot_ota.SetRW_ByteNum <= 4)
                        {
                            Bat_Can_RW_Cmd(g_cna_boot_ota.Dev_Addr, CAN_FUN_CODE_WRITE, g_cna_boot_ota.SetReg_Address, g_cna_boot_ota.SetRW_ByteNum, g_cna_boot_ota.T_Buff);
                        }
                        else 
                        {
                            Bat_Can_RW_Cmd(g_cna_boot_ota.Dev_Addr, CAN_FUN_CODE_WRITE, g_cna_boot_ota.SetReg_Address, 4, g_cna_boot_ota.T_Buff);
                            g_cna_boot_ota.SetReg_Address += 4;
                            g_cna_boot_ota.T_Buff[0] = g_cna_boot_ota.T_Buff[4];
                            g_cna_boot_ota.T_Buff[1] = g_cna_boot_ota.T_Buff[5];
                            g_cna_boot_ota.T_Buff[2] = g_cna_boot_ota.T_Buff[6];
                            g_cna_boot_ota.T_Buff[3] = g_cna_boot_ota.T_Buff[7];
                            Bat_Can_RW_Cmd(g_cna_boot_ota.Dev_Addr, CAN_FUN_CODE_WRITE, g_cna_boot_ota.SetReg_Address , 4, g_cna_boot_ota.T_Buff);
                        }
                        
                        
                    }
                    


                }
                catch (Exception ex)
                {
                    g_cna_boot_ota.RW_Enable = 0;//输入参数错误不写入
                    Console.WriteLine("异常！！！" + ex);

                }

            }

        }

        //======================================================================================
        /**
        * @brief  : ParameterInitGridview
        * @param  ：无
        * @return ：无
        * @details：初始化参数表
        **/
        private void ParameterInitGridview_1(ushort page_flag)
        {
            UInt16 Cycle_count = 0;
            //实例化一个datatable用来存储数据
            DataTable MyDataTable = new DataTable();//
            System.IO.FileStream fs = null;

            g_cna_boot_ota.Page_Control.Page_Gridview_ID =(ushort)Tree_List_enum.PACK_INFO;
            if (comboBox1_BMS_Dev.Text == "BMS_16S_XH_High_Voltage")
                fs = new System.IO.FileStream(@".\ConfigTable\\BMUSampData16s.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象
            else
                fs = new System.IO.FileStream(@".\ConfigTable\\BMUSampData.csv", System.IO.FileMode.Open);//读取通讯表 打开指定文件路径的文件流对象

            System.IO.StreamReader sr = new System.IO.StreamReader(fs, Encoding.GetEncoding("gb2312")); //初始化为读取 fs 所表示的文件流对象的流读取器
            Data_Info_Def Data_Info;
            string tempText = "";
            bool isFirst = true;

            while ((tempText = sr.ReadLine()) != null)
            {
                string[] FileRow_list = tempText.Split(new char[] { ',' }, StringSplitOptions.RemoveEmptyEntries);

                //一般第一行为标题，所以取出来作为标头
                if (isFirst)
                {
                    //MyDataTable.Columns.Add("一级菜单");
                    MyDataTable.Columns.Add("Name");
                    MyDataTable.Columns.Add("Device1");
                    MyDataTable.Columns.Add("Device2");
                    MyDataTable.Columns.Add("Device3");
                    MyDataTable.Columns.Add("Device4");
                    MyDataTable.Columns.Add("Device5");
                    MyDataTable.Columns.Add("Device6");
                    MyDataTable.Columns.Add("Device7");
                    MyDataTable.Columns.Add("Device8");
                    //MyDataTable.Columns.Add("Unit");
                    isFirst = false;
                }
                else//行列信息
                {
                    DataRow Row_list = MyDataTable.NewRow();

                    Data_Info.Reg_addr = Convert.ToUInt16(FileRow_list[(int)Cvs_List_ID.ADDRESS]);
                    Data_Info.Start_bit = Convert.ToByte(FileRow_list[(int)Cvs_List_ID.START_BIT]);
                    Data_Info.Bit_len = Convert.ToByte(FileRow_list[(int)Cvs_List_ID.BIT_LENGHT]);
                    Data_Info.Data_type = FileRow_list[(int)Cvs_List_ID.DATA__TYPE];
                    Data_Info.Data_name = FileRow_list[(int)Cvs_List_ID.NAME1_0];
                    Data_Info.Reg_Max = Convert.ToInt32(FileRow_list[(int)Cvs_List_ID.MAX]);
                    Data_Info.Reg_Min = Convert.ToInt32(FileRow_list[(int)Cvs_List_ID.MIN]);
                    Data_Info.Base_Reg_addr = Convert.ToUInt16(FileRow_list[(int)Cvs_List_ID.BASE]);

                    //Row_list[0] = FileRow_list[(int)Cvs_List_ID.CLASS1_1]; //一级菜单
                    Row_list[0] = FileRow_list[(int)Cvs_List_ID.NAME1_0]; //Name
                    Row_list[1] = 0; 

                    /*
                    if (Cycle_count < Data_Info_List.Length)
                    {
                        Data_Info_List[Cycle_count].Reg_addr = Data_Info.Reg_addr;
                        Data_Info_List[Cycle_count].Start_bit = Data_Info.Start_bit;
                        Data_Info_List[Cycle_count].Bit_len = Data_Info.Bit_len;
                        Data_Info_List[Cycle_count].Data_type = Data_Info.Data_type;
                        Data_Info_List[Cycle_count].Data_name = Data_Info.Data_name;
                        Data_Info_List[Cycle_count].Reg_Max = Data_Info.Reg_Max;
                        Data_Info_List[Cycle_count].Reg_Min = Data_Info.Reg_Min;
                        Data_Info_List[Cycle_count].Base_Reg_addr = Data_Info.Base_Reg_addr;

                    }
                    Cycle_count++;
                    */

                    MyDataTable.Rows.Add(Row_list);
                }
            }

            try
            {
                dataGridView1.DataSource = MyDataTable;  //展示到页面

            }
            catch (Exception ex)
            {
                Console.WriteLine("异常！！！" + ex);

            }


            sr.Close();
            fs.Close();

        }

        /**
          * @brief  : treeView_parameter_MouseClick
          * @param  ：object sender, ModbusTransportEventArgs e
          * @return ：无
          * @details：树状图鼠标选择回调函数
          **/
        private void treeView_parameter_MouseClick(object sender, MouseEventArgs e)
        {

            if (e.Button == System.Windows.Forms.MouseButtons.Left)  //单击鼠标左键才响应
            {
                // Get the node that was clicked
                TreeNode selectedNode = treeView_parameter.HitTest(e.Location).Node;

                if (selectedNode != null && selectedNode.Parent == null)
                {
                    //Click_count++;  //考虑在线程中从处理页面切换
                    if (selectedNode.Name == "GeneralInfo_node1")
                    {
                        g_cna_boot_ota.Page_Control.Tree_Gridview_Control = (ushort)Tree_List_enum.GENERAL_INFO;//置位标志  
                    }
                    else if (selectedNode.Name == "ParameterInfo_node2")
                    {
                        g_cna_boot_ota.Page_Control.Tree_Gridview_Control = (ushort)Tree_List_enum.PARAMETER_INFO;//置位标志
                    }
                    else if (selectedNode.Name == "Monitor_node3")
                    {
                        g_cna_boot_ota.Page_Control.Tree_Gridview_Control = (ushort)Tree_List_enum.MONITOR_INFO;//置位标志
                    }
                    else if (selectedNode.Name == "SystemRecord_node4")
                    {
                        g_cna_boot_ota.Page_Control.Tree_Gridview_Control = (ushort)Tree_List_enum.RECORD_INFO;//置位标志
                    }
                    else if (selectedNode.Name == "HistoryFault_node5")
                    {
                        g_cna_boot_ota.Page_Control.Tree_Gridview_Control = (ushort)Tree_List_enum.HISTORY_FAULT_INFO;//置位标志
                    }
                    else if (selectedNode.Name == "FaultCount_node6")
                    {
                        g_cna_boot_ota.Page_Control.Tree_Gridview_Control = (ushort)Tree_List_enum.CLUSTER_INFO;//置位标志
                    }
                    else if (selectedNode.Name == "PackInfo_node7")
                    {
                        g_cna_boot_ota.Page_Control.Tree_Gridview_Control = (ushort)Tree_List_enum.PACK_INFO;//置位标志
                    }
                    else if (selectedNode.Name == "DeviceInfo_node8")
                    {
                        g_cna_boot_ota.Page_Control.Tree_Gridview_Control = (ushort)Tree_List_enum.DEVICE_INFO;//置位标志
                    }
                    else
                    {

                    }
                    g_cna_boot_ota.Variable.CircleToReadPointer = 0;
                    g_cna_boot_ota.Variable.Can_Recive_Point = 0;
                    ReadWrite_page_switch(g_cna_boot_ota.Page_Control.Tree_Gridview_Control);
                    // ...
                    // Do something with the selected node here...
                }

            }

        }

        /**
          * @brief  : ReadWrite_page_switch
          * @param  ：object sender, ModbusTransportEventArgs e
          * @return ：无
          * @details：读写页面切换 响应tree点击事件触发
          **/
        private void ReadWrite_page_switch(ushort page_flag)
        {

            if (checkBox1.Checked == true)//监听模式
            {
                ParameterInitGridview_1(0);
                
            }
            else
            {
                ParameterInitGridview(g_cna_boot_ota.Page_Control.Tree_Gridview_Control);
            }

                for (ushort i = 0; i < 300; i++)
            {
               // g_cna_boot_ota.Rx_buf[0][i]=0;
            }
            switch (page_flag)
            {

                case (ushort)Tree_List_enum.GENERAL_INFO:
                    {
                        if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control != g_cna_boot_ota.Page_Control.Page_Gridview_ID) //防止频繁刷新导致卡顿
                            ParameterInitGridview(page_flag);
                        //g_cna_boot_ota.Slave_ID = 0xFF;
                        g_cna_boot_ota.Base_addr = List_Base_Addr[(ushort)Tree_List_enum.GENERAL_INFO];
                        g_cna_boot_ota.Reg_Address = (ushort)(0X0000 + g_cna_boot_ota.Base_addr);
                        //g_cna_boot_ota.RW_RegNum = 0x36; //寄存器数量
                        //g_cna_boot_ota.RW_Code = 0x03;


                    }
                    break;
                case (ushort)Tree_List_enum.PARAMETER_INFO:
                    {
                        if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control != g_cna_boot_ota.Page_Control.Page_Gridview_ID) //防止频繁刷新导致卡顿
                            ParameterInitGridview(page_flag);

                        //g_cna_boot_ota.Slave_ID = 0xFF;
                        g_cna_boot_ota.Base_addr = List_Base_Addr[(ushort)Tree_List_enum.PARAMETER_INFO];
                        g_cna_boot_ota.Reg_Address = (ushort)(0X0000 + g_cna_boot_ota.Base_addr);
                        //g_cna_boot_ota.RW_RegNum = 124;
                        //g_cna_boot_ota.RW_Code = 0x03;

                    }

                    break;
                case (ushort)Tree_List_enum.MONITOR_INFO:
                    {

                        if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control != g_cna_boot_ota.Page_Control.Page_Gridview_ID) //防止频繁刷新导致卡顿
                            ParameterInitGridview(page_flag);

                        //g_cna_boot_ota.Slave_ID = 0xFF;
                        g_cna_boot_ota.Base_addr = List_Base_Addr[(ushort)Tree_List_enum.MONITOR_INFO];
                        g_cna_boot_ota.Reg_Address = (ushort)(0X0000 + g_cna_boot_ota.Base_addr);
                        //g_cna_boot_ota.RW_RegNum = 48;
                        //g_cna_boot_ota.RW_Code = 0x03;

                    }

                    break;
                case (ushort)Tree_List_enum.RECORD_INFO:
                    {

                        if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control != g_cna_boot_ota.Page_Control.Page_Gridview_ID) //防止频繁刷新导致卡顿
                            ParameterInitGridview(page_flag);
                        //g_cna_boot_ota.Slave_ID = 0xFF;
                        g_cna_boot_ota.Base_addr = List_Base_Addr[(ushort)Tree_List_enum.RECORD_INFO];
                        g_cna_boot_ota.Reg_Address = (ushort)(0X0000 + g_cna_boot_ota.Base_addr);
                        //g_cna_boot_ota.RW_RegNum =20;
                        //g_cna_boot_ota.RW_Code = 0x03;

                    }
                    break;
                case (ushort)Tree_List_enum.SYSTEM_INFO:
                    {


                    }

                    break;
                case (ushort)Tree_List_enum.HISTORY_FAULT_INFO:
                    {
                        if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control != g_cna_boot_ota.Page_Control.Page_Gridview_ID) //防止频繁刷新导致卡顿
                            ParameterInitGridview(page_flag);
                        //g_cna_boot_ota.Slave_ID = 0xFF;
                        g_cna_boot_ota.Base_addr = List_Base_Addr[(ushort)Tree_List_enum.HISTORY_FAULT_INFO];
                        g_cna_boot_ota.Reg_Address = (ushort)(0X0000 + g_cna_boot_ota.Base_addr);
                        //g_cna_boot_ota.RW_RegNum = 64;
                        //g_cna_boot_ota.RW_Code = 0x03;


                    }

                    break;
                case (ushort)Tree_List_enum.CLUSTER_INFO:
                    {

                        if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control != g_cna_boot_ota.Page_Control.Page_Gridview_ID) //防止频繁刷新导致卡顿
                            ParameterInitGridview(page_flag);
                        //g_cna_boot_ota.Slave_ID = 0xFF;
                        g_cna_boot_ota.Base_addr = List_Base_Addr[(ushort)Tree_List_enum.CLUSTER_INFO];
                        g_cna_boot_ota.Reg_Address = (ushort)(0X0000 + g_cna_boot_ota.Base_addr);
                        //g_cna_boot_ota.RW_RegNum = 120;
                        //g_cna_boot_ota.RW_Code = 0x03;


                    }
                    break;
                   case (ushort)Tree_List_enum.PACK_INFO:
                    {

                        if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control != g_cna_boot_ota.Page_Control.Page_Gridview_ID) //防止频繁刷新导致卡顿
                            ParameterInitGridview(page_flag);
                        //g_cna_boot_ota.Slave_ID = 0xFF;
                        g_cna_boot_ota.Base_addr = List_Base_Addr[(ushort)Tree_List_enum.PACK_INFO];
                        g_cna_boot_ota.Reg_Address = (ushort)(0X0000 + g_cna_boot_ota.Base_addr);
                        //g_cna_boot_ota.RW_RegNum = 74;
                        //g_cna_boot_ota.RW_Code = 0x03;


                    }
                    break;
                   case (ushort)Tree_List_enum.DEVICE_INFO:
                    {

                        if (g_cna_boot_ota.Page_Control.Tree_Gridview_Control != g_cna_boot_ota.Page_Control.Page_Gridview_ID) //防止频繁刷新导致卡顿
                            ParameterInitGridview(page_flag);
                        //g_cna_boot_ota.Slave_ID = 0xFF;
                        g_cna_boot_ota.Base_addr = List_Base_Addr[(ushort)Tree_List_enum.DEVICE_INFO];
                        g_cna_boot_ota.Reg_Address = (ushort)(0X0000 + g_cna_boot_ota.Base_addr);
                        //g_cna_boot_ota.RW_RegNum = 74;
                        //g_cna_boot_ota.RW_Code = 0x03;


                    }
                    break;

                default:
                    Console.WriteLine("你输入了错误的信息");
                    break;
            }

            //g_cna_boot_ota.RW_Enable = 0;//读取使能

        }


        //***********************************************************************************************************************************************
        /**
        * @brief  : setTag
        * @param  ：MainWinFormWidth;//定义当前窗体的宽度  MainWinFormHeight;//定义当前窗体的高度
        * @return ：无
        * @details：无
        **/
        #region 控件大小随窗体大小等比例缩放    
        private float MainWinFormWidth;//定义当前窗体的宽度
        private float MainWinFormHeight;//定义当前窗体的高度
        private void setTag(Control cons)
        {
            foreach (Control con in cons.Controls)
            {
                con.Tag = con.Width + ";" + con.Height + ";" + con.Left + ";" + con.Top + ";" + con.Font.Size;
                if (con.Controls.Count > 0)
                {
                    setTag(con);
                }
            }
        }
        private void setControls(float newx, float newy, Control cons)
        {
            //遍历窗体中的控件，重新设置控件的值
            foreach (Control con in cons.Controls)
            {
                //获取控件的Tag属性值，并分割后存储字符串数组
                if (con.Tag != null)
                {
                    string[] mytag = con.Tag.ToString().Split(new char[] { ';' });
                    //根据窗体缩放的比例确定控件的值
                    con.Width = Convert.ToInt32(System.Convert.ToSingle(mytag[0]) * newx);//宽度
                    con.Height = Convert.ToInt32(System.Convert.ToSingle(mytag[1]) * newy);//高度
                    con.Left = Convert.ToInt32(System.Convert.ToSingle(mytag[2]) * newx);//左边距
                    con.Top = Convert.ToInt32(System.Convert.ToSingle(mytag[3]) * newy);//顶边距
                    Single currentSize = System.Convert.ToSingle(mytag[4]) * newy;//字体大小
                    con.Font = new Font(con.Font.Name, currentSize, con.Font.Style, con.Font.Unit);
                    if (con.Controls.Count > 0)
                    {
                        setControls(newx, newy, con);
                    }
                }
            }
        }
        private void Form1_Resize(object sender, EventArgs e)
        {
            float newx = (this.Width) / MainWinFormWidth;
            float newy = (this.Height) / MainWinFormHeight;
            //考虑限制控件缩小下限
            setControls(newx, newy, this);
        }


        #endregion

        private void selectFileButton_Click(object sender, EventArgs e)
        {
            Button button = (Button)sender;
            if (button.Text == "打开文件")
            {
                OpenFileDialog openFileDialog = new OpenFileDialog();
                openFileDialog.Filter = "|*.bin";//筛选文件类型为bin文件

                if (openFileDialog.ShowDialog() == DialogResult.OK)//
                {
                    this.pathTextBox.Text = openFileDialog.FileName.ToString();
                }
            }

        }
        /* 阻塞式精确延时函数，单位ms */
        public bool Dalay(int ms)
        {
            DateTime now = DateTime.Now;
            int s;
            do
            {
                TimeSpan spand = DateTime.Now - now;
                s = spand.Minutes * 60 * 1000 + spand.Seconds * 1000 + spand.Milliseconds;
                Application.DoEvents();
            }
            while (s < ms);
            return true;
        }
        private void Delay(UInt32 value)
        {
            while ((value--) ==0) ;

        }
        private void NowDownloadProgressEvent(UInt32 value)
        {

            NowDownloadProgress count = new NowDownloadProgress(UploadFileProgress);
            this.Invoke(count, value);
        }
        private void UploadFileProgress(UInt32 count)
        {
            if (count > 1000)
                count = 1000;
            DownloadProgressBar.Value = (int)count;
        }
        private void downloadButton_Click(object sender, EventArgs e)
        {
            Button button = (Button)sender;
            if (button.Text == "开始升级"|| downloadButton.Text == "升级完成"||downloadButton.Text == "升级超时")
            {
               
                NowDownloadProgressEvent(0);//升级进度条
                button.Text = "正在下载";

                Path = pathTextBox.Text.ToString();
                Get_Boot_Ota_File_Info();
                g_cna_boot_ota.Can_Boot_Ota_Step = 0;
                if (my_Can_Config.m_bOpen == 1)
                {
                    g_cna_boot_ota.Can_Boot_state = 1;//开始升级
                }
            }
            else if (button.Text == "正在下载")
            {          
                NowDownloadProgressEvent(0);//升级进度条

                //停止 复位状态
                button.Text = "开始升级";
            }
        }
        //文件大小 单位Kb 不足1K的按1k计算
        private UInt32 FileSize_Kb(FileStream fileStream)
        {
            UInt32 Size = 0;

            if ((fileStream.Length % 1024) > 0)
            {
                Size = 1;
            }
            Size += (UInt32)(fileStream.Length / 1024);
            return Size;
        }
        /**
        * @brief  : Get_Boot_Ota_File_Info
        * @param  ：CAN ID 构成 分解变量
        * @return ：0 错误  1正常
        * @details：获取升级文件基本信息到结构体进行
        **/
        private UInt16 Get_Boot_Ota_File_Info()
        {
            g_cna_boot_ota.File_Info.fileStream = new FileStream(@path, FileMode.Open, FileAccess.Read);//文件
            g_cna_boot_ota.File_Info.fileName = System.IO.Path.GetFileName(path);
            g_cna_boot_ota.File_Info.file_size_byte = g_cna_boot_ota.File_Info.fileStream.Length;
            g_cna_boot_ota.File_Info.Max_kb = FileSize_Kb(g_cna_boot_ota.File_Info.fileStream);

            if (g_cna_boot_ota.File_Info.file_size_byte > 1024 * 1024 || g_cna_boot_ota.File_Info.file_size_byte < 0x2048)
            {
                Invoke((new Action(() => {//C# 3.0以后代替委托的新方法
                    textBox1_recive.AppendText(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss:ffff") + "  错误：升级文件大小异常！：" + "\r\n");
                })));

                return 0;
            }
            g_cna_boot_ota.File_Info.fileStream.Read(g_cna_boot_ota.File_Info.File_Bin_Buff, 0, (int)g_cna_boot_ota.File_Info.file_size_byte);//读取文件数据

            Byte[] Hardware_v = new byte[4];
            Byte[] Software_v = new byte[4];
            for (ushort i = 0; i < 12; i++)
            {
              g_cna_boot_ota.File_Info.PROGRAM_BUILD_TIME[i] = (char)g_cna_boot_ota.File_Info.File_Bin_Buff[0x400+i];
              if (i < 4)
              {
                    Hardware_v[i] = g_cna_boot_ota.File_Info.File_Bin_Buff[0x40C + i];
                    Software_v[i] = g_cna_boot_ota.File_Info.File_Bin_Buff[0x414 + i];
              }
            }
            string PROGRAM_BUILD_TIME = new string(g_cna_boot_ota.File_Info.PROGRAM_BUILD_TIME);

            // 使用UTF-8编码将byte数组转换为字符串  
            //string Hardware_v_str = Encoding.UTF8.GetString(Hardware_v);
            //string Software_v_str = Encoding.UTF8.GetString(Software_v);
            

            g_cna_boot_ota.File_Info.HARDWARE_VERSION = BitConverter.ToUInt32(Hardware_v, 0);
            g_cna_boot_ota.File_Info.SOFTWARE_VERSION = BitConverter.ToUInt32(Software_v, 0);

            UInt32 PackCrc32 = PY_CRC_32_M(g_cna_boot_ota.File_Info.File_Bin_Buff, (uint)g_cna_boot_ota.File_Info.file_size_byte);
            Invoke((new Action(() => {//C# 3.0以后代替委托的新方法
                textBox1_recive.AppendText(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss:ffff") + "  升级包名称：" + g_cna_boot_ota.File_Info.fileName + "  升级包大小(字节)：" + g_cna_boot_ota.File_Info.file_size_byte.ToString()
                    + "  硬件版本：V" + g_cna_boot_ota.File_Info.HARDWARE_VERSION.ToString() + "  软件版本：V" + g_cna_boot_ota.File_Info.SOFTWARE_VERSION.ToString() 
                    + "  软件编译时间：T " + PROGRAM_BUILD_TIME
                    + "\r\n");
            })));

            //可以考虑获取bin文件中固定位置的信息显示出来 比如软件版本 硬件版本 编译日期等
            g_cna_boot_ota.File_Info.fileStream.Close();
            return 1;

        }

        private void Stop_Jump_Button_Click(object sender, EventArgs e)
        {
            Boot_Tx_cmd_Frame(STOP_JUMP);

        }
        /* 阻塞式精确延时函数，单位ms */
        public bool Dalay_ms(int ms)
        {
            DateTime now = DateTime.Now;
            int s;
            do
            {
                TimeSpan spand = DateTime.Now - now;
                s = spand.Minutes * 60 * 1000 + spand.Seconds * 1000 + spand.Milliseconds;
                Application.DoEvents();
            }
            while (s < ms);
            return true;
        }

        private void treeView_parameter_AfterSelect(object sender, TreeViewEventArgs e)
        {

        }
    }
}
/*
 * v->Variable.RWDataLength =0X7C
 * v->Variable.CanDataAddress=0
 * v->Variable.RamDataAddress=0X20003420
 * v->Variable.RW_CAN_Frame_Num =0x1F
 *  v->State.State_bits.bit.ReplyState=1;//从机回复标志置位
 */










