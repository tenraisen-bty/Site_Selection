# city.R - Mesafe Hesaplama ve Temizlik Modülü
library(dplyr)
library(readxl)
library(stringr)
library(tidyselect)

cat(">> [city.R] Yukleniyor...\n")

# --- 1. TEMİZLİK FONKSİYONU ---
clean_cities <- function(sehir_vektoru) {
  temp_vec <- sehir_vektoru %>%
    str_replace_all("\u011e", "g") %>% str_replace_all("\u015e", "s") %>%
    str_replace_all("\u0130", "i") %>% str_replace_all("I", "i") %>%
    str_replace_all("\u00d6", "o") %>% str_replace_all("\u00dc", "u") %>%
    str_replace_all("\u00c7", "c") %>%
    str_replace_all("\u011f", "g") %>% str_replace_all("\u015f", "s") %>%
    str_replace_all("\u0131", "i") %>% str_replace_all("\u00f6", "o") %>%
    str_replace_all("\u00fc", "u") %>% str_replace_all("\u00e7", "c") %>%
    tolower()
  
  case_when(
    temp_vec == "afyon" ~ "afyonkarahisar",
    temp_vec == "antep" ~ "gaziantep",
    temp_vec == "maras" ~ "kahramanmaras",
    temp_vec == "icel" ~ "mersin",
    str_detect(temp_vec, "adapazari") ~ "sakarya",
    str_detect(temp_vec, "izmit") ~ "kocaeli",
    temp_vec == "urfa" ~ "sanliurfa",
    TRUE ~ temp_vec 
  )
}

# --- 2. MESAFE HESABI ---
if(file.exists("crfp1_df.xlsx")) {
  crfp_df <- read_excel("crfp1_df.xlsx")
  
  # Anahtarı oluştur
  crfp_df$Join_Key <- clean_cities(crfp_df$Cities)
  
  icrfp_df <- crfp_df %>%
    mutate(across(starts_with("City"), ~ {
      MAX = max(., na.rm=T)
      MIN = min(., na.rm=T)
      vals <- .; vals[is.na(vals)] <- MAX
      if((MAX-MIN)==0) 0 else ((MAX+MIN)-vals - MIN)/(MAX-MIN)
    })) %>%
    rowwise() %>%
    mutate(Ortalama_Mesafe_Puani = mean(c_across(starts_with("City")))) %>%
    ungroup() %>%
    # KRİTİK DÜZELTME: Cities sütununu burada tutuyoruz!
    select(Join_Key, Cities, Ortalama_Mesafe_Puani) 
    
} else {
  stop("HATA: 'crfp1_df.xlsx' dosyasi city.R tarafindan bulunamadi!")
}