import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# --- App Instellingen ---
st.set_page_config(page_title="Alfano 6 Analyzer", page_icon="🏎️", layout="wide")
st.title("🏁 Alfano 6 Analyzer - Genk")

# --- Zijbalk voor instellingen ---
st.sidebar.header("Instellingen")
limit_rpm = st.sidebar.number_input("Motor Begrenzer (RPM)", value=13000, step=100)

st.write("Upload je Alfano CSV-bestanden hieronder om direct je rijstijl en gearing te analyseren.")

# --- Bestand Upload Knop ---
uploaded_files = st.file_uploader("Selecteer CSV bestanden", type="csv", accept_multiple_files=True)

if uploaded_files:
    all_stats = []
    
    st.subheader("📊 Sessie Overzicht")
    
    # Verwerk elk geüpload bestand
    for file in uploaded_files:
        try:
            df = pd.read_csv(file)
            df.columns = [c.strip() for c in df.columns]
            
            if 'RPM' not in df.columns or 'Gf. X' not in df.columns:
                continue
                
            max_rpm = df['RPM'].max()
            limiter_time = (df['RPM'] >= (limit_rpm - 50)).sum() * 0.1
            coasting_mask = (df['RPM'].diff() < -20) & (df['Gf. X'] > 940) & (df['Gf. X'] < 1000)
            coasting_pts = coasting_mask.sum()
            
            # Probeer rondenummer uit naam te halen
            try:
                ronde_num = file.name.split('_')[1]
            except:
                ronde_num = file.name[:6]
                
            all_stats.append({
                "Ronde": ronde_num,
                "Max RPM": max_rpm,
                "Op Begrenzer (sec)": round(limiter_time, 1),
                "Coasting Fouten": coasting_pts,
                "Data": df, # Bewaar data voor de grafiek
                "Mask": coasting_mask
            })
        except Exception as e:
            st.error(f"Fout bij lezen van {file.name}: {e}")

    # Toon de tabel als er data is
    if all_stats:
        summary_df = pd.DataFrame(all_stats)
        # Sorteer op ronde
        try:
            summary_df['Sort'] = pd.to_numeric(summary_df['Ronde'])
            summary_df = summary_df.sort_values(by="Sort").drop('Sort', axis=1)
        except:
            summary_df = summary_df.sort_values(by="Ronde")
            
        # Laat tabel mooi zien
        st.dataframe(summary_df.drop(columns=['Data', 'Mask']), use_container_width=True)
        
        # --- Detail Analyse (Grafieken) ---
        st.markdown("---")
        st.subheader("📈 Gedetailleerde Ronde Analyse")
        
        # Dropdown om een specifieke ronde te kiezen voor de grafiek
        ronde_keuzes = summary_df['Ronde'].tolist()
        gekozen_ronde = st.selectbox("Kies een ronde om de grafiek te bekijken:", ronde_keuzes)
        
        # Haal de data op van de gekozen ronde
        ronde_data = next(item for item in all_stats if item["Ronde"] == gekozen_ronde)
        df_plot = ronde_data['Data']
        mask_plot = ronde_data['Mask']
        
        # Teken de grafiek
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
        
        ax1.plot(df_plot['RPM'], color='blue', label='RPM')
        ax1.axhline(y=limit_rpm, color='red', linestyle='--', label='Begrenzer')
        ax1.set_title(f"Toerental - Ronde {gekozen_ronde}")
        ax1.legend()
        ax1.grid(True)
        
        ax2.plot(df_plot['Gf. X'], color='green', label='G-kracht (X)')
        ax2.axhline(y=1000, color='black')
        ax2.fill_between(range(len(df_plot)), 940, 1000, where=mask_plot, color='orange', alpha=0.6, label='Coasting Zone')
        ax2.set_title("Remgedrag & Laten Rollen")
        ax2.legend()
        ax2.grid(True)
        
        st.pyplot(fig)
