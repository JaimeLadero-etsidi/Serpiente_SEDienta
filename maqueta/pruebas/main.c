/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Main program body
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2026 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
/* USER CODE END Header */
/* Includes ------------------------------------------------------------------*/
#include "main.h"
#include "adc.h"
#include "dma.h"
#include "i2c.h"
#include "tim.h"
#include "gpio.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */

#include <stdio.h>
#include <string.h>

/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */

/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */
#define NLED     256
#define WS_T0    38      /* bit 0: 0,4 us en alto (periodo 120 ciclos a 96 MHz = 1,25 us) */
#define WS_T1    77      /* bit 1: 0,8 us en alto */
#define WS_RESET 60      /* 60 x 1,25 us = 75 us en bajo al final de cada trama */
#define BRILLO   255     /* color pedido; el limite real lo pone LIMITE */
#define LIMITE   38      /* 15 % de 255: brillo maximo de cualquier LED, siempre */
#define PRUEBA_PE9 0     /* 1: PE9 con PWM fijo al 50 % para medir con el polimetro; 0: pruebas normales */
#define LCD_RS   0x01    /* bits del PCF8574: P0 = RS, P2 = EN, P3 = luz, P4-P7 = D4-D7 */
#define LCD_EN   0x04
#define LCD_BL   0x08
/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/

/* USER CODE BEGIN PV */
static uint16_t ws_buf[NLED * 24 + WS_RESET];
static uint8_t leds[NLED][3];          /* r, g, b de cada LED */
static volatile uint8_t ws_ocupado;
static uint8_t lcd_dir;                /* direccion I2C de 8 bits; 0 = LCD no encontrado */
volatile uint16_t joy_x, joy_y;        /* para verlas en Live Expressions */
volatile uint8_t joy_sw, bot_a, bot_b;
/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
/* USER CODE BEGIN PFP */

/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */

static void ws_enviar(void)
{
  while (ws_ocupado) {}
  uint32_t k = 0;
  for (uint32_t i = 0; i < NLED; i++) {
    uint32_t r = (leds[i][0] * LIMITE + 127) / 255;   /* limite de brillo para todos los LED */
    uint32_t g = (leds[i][1] * LIMITE + 127) / 255;
    uint32_t b = (leds[i][2] * LIMITE + 127) / 255;
    uint32_t c = (g << 16) | (r << 8) | b;            /* orden GRB */
    for (int b = 23; b >= 0; b--) {
      ws_buf[k++] = (c & (1UL << b)) ? WS_T1 : WS_T0;
    }
  }
  for (uint32_t i = 0; i < WS_RESET; i++) {
    ws_buf[k++] = 0;
  }
  ws_ocupado = 1;
  HAL_TIM_PWM_Start_DMA(&htim1, TIM_CHANNEL_1, (uint32_t *)ws_buf, (uint16_t)k);
}

void HAL_TIM_PWM_PulseFinishedCallback(TIM_HandleTypeDef *htim)
{
  if (htim->Instance == TIM1) {
    HAL_TIM_PWM_Stop_DMA(&htim1, TIM_CHANNEL_1);
    ws_ocupado = 0;
  }
}

static void leds_todos(uint8_t r, uint8_t g, uint8_t b)
{
  for (uint32_t i = 0; i < NLED; i++) {
    leds[i][0] = r;
    leds[i][1] = g;
    leds[i][2] = b;
  }
}

/* Pantalla: x de 0 (izquierda) a 15 (derecha), y de 0 (arriba) a 15 (abajo).
   La matriz va en zigzag por columnas: el LED 0 esta arriba a la izquierda, las columnas pares
   bajan y las impares suben (comprobado con la prueba de esquinas el 21-12-2026). */
static uint16_t xy(uint8_t x, uint8_t y)
{
  return (x & 1) ? (uint16_t)(x * 16 + 15 - y) : (uint16_t)(x * 16 + y);
}

static void zumb_tono(uint32_t hz)
{
  if (hz == 0) {
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_3, 0);
    return;
  }
  uint32_t arr = 1000000UL / hz - 1;   /* TIM3 cuenta a 1 MHz */
  __HAL_TIM_SET_AUTORELOAD(&htim3, arr);
  __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_3, (arr + 1) / 2);
  __HAL_TIM_SET_COUNTER(&htim3, 0);
}

static uint16_t adc_leer(uint32_t canal)
{
  ADC_ChannelConfTypeDef s = {0};
  s.Channel = canal;
  s.Rank = 1;
  s.SamplingTime = ADC_SAMPLETIME_84CYCLES;
  HAL_ADC_ConfigChannel(&hadc1, &s);
  HAL_ADC_Start(&hadc1);
  HAL_ADC_PollForConversion(&hadc1, 10);
  uint16_t v = (uint16_t)HAL_ADC_GetValue(&hadc1);
  HAL_ADC_Stop(&hadc1);
  return v;
}

static void lcd_nibble(uint8_t d, uint8_t rs)
{
  uint8_t v = (uint8_t)((d & 0xF0) | LCD_BL | (rs ? LCD_RS : 0));
  uint8_t t[3] = { v, (uint8_t)(v | LCD_EN), v };
  HAL_I2C_Master_Transmit(&hi2c3, lcd_dir, t, 3, 10);
}

static void lcd_byte(uint8_t b, uint8_t rs)
{
  lcd_nibble(b & 0xF0, rs);
  lcd_nibble((uint8_t)(b << 4), rs);
}

static void lcd_init(void)
{
  HAL_Delay(50);
  lcd_nibble(0x30, 0); HAL_Delay(5);
  lcd_nibble(0x30, 0); HAL_Delay(1);
  lcd_nibble(0x30, 0); HAL_Delay(1);
  lcd_nibble(0x20, 0); HAL_Delay(1);   /* pasa a 4 bits */
  lcd_byte(0x28, 0);                   /* 4 bits, 2 lineas */
  lcd_byte(0x0C, 0);                   /* pantalla encendida, sin cursor */
  lcd_byte(0x06, 0);                   /* el cursor avanza */
  lcd_byte(0x01, 0); HAL_Delay(2);     /* borrar */
}

static void lcd_texto(uint8_t fila, const char *s)
{
  lcd_byte((uint8_t)(0x80 | (fila ? 0x40 : 0x00)), 0);
  for (uint8_t i = 0; i < 16; i++) {
    lcd_byte(*s ? (uint8_t)*s++ : (uint8_t)' ', 1);
  }
}

static uint8_t lcd_buscar(void)
{
  for (uint8_t a = 0x20; a <= 0x3F; a++) {
    if (HAL_I2C_IsDeviceReady(&hi2c3, (uint16_t)(a << 1), 2, 10) == HAL_OK) {
      return (uint8_t)(a << 1);
    }
  }
  return 0;
}

/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{

  /* USER CODE BEGIN 1 */

  /* USER CODE END 1 */

  /* MCU Configuration--------------------------------------------------------*/

  /* Reset of all peripherals, Initializes the Flash interface and the Systick. */
  HAL_Init();

  /* USER CODE BEGIN Init */

  /* USER CODE END Init */

  /* Configure the system clock */
  SystemClock_Config();

  /* USER CODE BEGIN SysInit */

  /* USER CODE END SysInit */

  /* Initialize all configured peripherals */
  MX_GPIO_Init();
  MX_DMA_Init();
  MX_TIM1_Init();
  MX_ADC1_Init();
  MX_I2C3_Init();
  MX_TIM3_Init();
  /* USER CODE BEGIN 2 */
#if PRUEBA_PE9
  /* PE9 con PWM continuo al 50 %: medir PE9 (unos 1,6 V), pata 3 del chip y verde de la matriz (unos 2,5 V) */
  if (HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1) != HAL_OK) {
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET);   /* LED rojo: el timer no arranca */
  }
  __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, 60);
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_SET);     /* LED verde: prueba de PE9 en marcha */
  while (1) {}
#endif

  char t[17];
  uint8_t color = 0, sw_ant = 0;
  uint32_t tono_ant = 0, vuelta = 0;

  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_15, GPIO_PIN_SET);       /* LED azul: el programa arranca */
  HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_3);

  /* Prueba 1: zumbador, dos pitidos */
  zumb_tono(440); HAL_Delay(300);
  zumb_tono(880); HAL_Delay(300);
  zumb_tono(0);

  /* Prueba 2: LCD */
  lcd_dir = lcd_buscar();
  if (lcd_dir) {
    lcd_init();
    lcd_texto(0, "SNAKE  PRUEBAS");
    snprintf(t, sizeof t, "LCD en 0x%02X", lcd_dir >> 1);
    lcd_texto(1, t);
  } else {
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET);     /* LED rojo: no se encuentra el LCD */
  }

  /* Prueba 3: matriz. Rojo, verde y azul enteros, un punto que recorre los 256 LED y las 4 esquinas */
  leds_todos(BRILLO, 0, 0); ws_enviar(); HAL_Delay(1000);
  leds_todos(0, BRILLO, 0); ws_enviar(); HAL_Delay(1000);
  leds_todos(0, 0, BRILLO); ws_enviar(); HAL_Delay(1000);
  for (uint32_t i = 0; i < NLED; i++) {
    leds_todos(0, 0, 0);
    leds[i][0] = leds[i][1] = leds[i][2] = BRILLO;
    ws_enviar();
    HAL_Delay(15);
  }
  leds_todos(0, 0, 0);
  leds[xy(0, 0)][0] = BRILLO;               /* rojo:   arriba a la izquierda */
  leds[xy(15, 0)][1] = BRILLO;              /* verde:  arriba a la derecha */
  leds[xy(0, 15)][2] = BRILLO;              /* azul:   abajo a la izquierda */
  memset(leds[xy(15, 15)], BRILLO, 3);      /* blanco: abajo a la derecha */
  ws_enviar();
  HAL_Delay(3000);

  /* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  while (1)
  {
    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
    /* Prueba 4: joystick y pulsadores en bucle */
    joy_x = 4095 - adc_leer(ADC_CHANNEL_1);   /* VRx va al reves en el montaje: se invierte */
    joy_y = adc_leer(ADC_CHANNEL_2);
    joy_sw = HAL_GPIO_ReadPin(GPIOC, GPIO_PIN_1) == GPIO_PIN_RESET;
    bot_a = HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_0) == GPIO_PIN_RESET;
    bot_b = HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_1) == GPIO_PIN_RESET;

    if (joy_sw && !sw_ant) {
      color = (uint8_t)((color + 1) % 3);   /* pulsar la seta cambia el color del punto */
    }
    sw_ant = joy_sw;

    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, bot_a ? GPIO_PIN_SET : GPIO_PIN_RESET);   /* verde */
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_13, bot_b ? GPIO_PIN_SET : GPIO_PIN_RESET);   /* naranja */

    uint32_t tono = bot_a ? 523 : (bot_b ? 659 : 0);   /* A suena do, B suena mi */
    if (tono != tono_ant) {
      zumb_tono(tono);
      tono_ant = tono;
    }

    leds_todos(0, 0, 0);
    /* VRy mueve en horizontal y VRx (invertido) en vertical, como se comprobo en las pruebas */
    leds[xy((uint8_t)(joy_y * 16 / 4096), (uint8_t)(joy_x * 16 / 4096))][color] = BRILLO;
    ws_enviar();

    vuelta++;
    if (lcd_dir && vuelta % 10 == 0) {
      snprintf(t, sizeof t, "X%4u  Y%4u", (unsigned)joy_x, (unsigned)joy_y);
      lcd_texto(0, t);
      snprintf(t, sizeof t, "SW%c  A%c  B%c", joy_sw ? '1' : '0', bot_a ? '1' : '0', bot_b ? '1' : '0');
      lcd_texto(1, t);
    }
    if (vuelta % 25 == 0) {
      HAL_GPIO_TogglePin(GPIOD, GPIO_PIN_15);   /* azul parpadeando: el bucle esta vivo */
    }
    HAL_Delay(20);
  }
  /* USER CODE END 3 */
}

/**
  * @brief System Clock Configuration
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  /** Configure the main internal regulator output voltage
  */
  __HAL_RCC_PWR_CLK_ENABLE();
  __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);

  /** Initializes the RCC Oscillators according to the specified parameters
  * in the RCC_OscInitTypeDef structure.
  */
  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSE;
  RCC_OscInitStruct.HSEState = RCC_HSE_ON;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSE;
  RCC_OscInitStruct.PLL.PLLM = 4;
  RCC_OscInitStruct.PLL.PLLN = 96;
  RCC_OscInitStruct.PLL.PLLP = RCC_PLLP_DIV2;
  RCC_OscInitStruct.PLL.PLLQ = 4;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  /** Initializes the CPU, AHB and APB buses clocks
  */
  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK|RCC_CLOCKTYPE_SYSCLK
                              |RCC_CLOCKTYPE_PCLK1|RCC_CLOCKTYPE_PCLK2;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV2;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV2;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_3) != HAL_OK)
  {
    Error_Handler();
  }
}

/* USER CODE BEGIN 4 */

/* USER CODE END 4 */

/**
  * @brief  This function is executed in case of error occurrence.
  * @retval None
  */
void Error_Handler(void)
{
  /* USER CODE BEGIN Error_Handler_Debug */
  /* User can add his own implementation to report the HAL error return state */
  __disable_irq();
  while (1)
  {
  }
  /* USER CODE END Error_Handler_Debug */
}
#ifdef USE_FULL_ASSERT
/**
  * @brief  Reports the name of the source file and the source line number
  *         where the assert_param error has occurred.
  * @param  file: pointer to the source file name
  * @param  line: assert_param error line source number
  * @retval None
  */
void assert_failed(uint8_t *file, uint32_t line)
{
  /* USER CODE BEGIN 6 */
  /* User can add his own implementation to report the file name and line number,
     ex: printf("Wrong parameters value: file %s on line %d\r\n", file, line) */
  /* USER CODE END 6 */
}
#endif /* USE_FULL_ASSERT */
