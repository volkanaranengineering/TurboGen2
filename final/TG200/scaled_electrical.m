function p=scaled_electrical(d,hp,s,n,v)
p=electrical_defaults_400(d,hp);
% Preserve per-unit torque, current, voltage drop and stored energy per watt.
for pair={'rated_W','Cgen_J_K','Crect_J_K'},k=pair{1};p.(k)=p.(k)*s;end
for pair={'rated_Nm','gen_T','torque_rate_Nm_s'},k=pair{1};p.(k)=p.(k)*s/n;end
for pair={'Vref','Vfloor','rect_V','brake_on_V','brake_full_V','load_disconnect_V'},k=pair{1};p.(k)=p.(k)*v;end
for pair={'Igen_max_A','Iload_max_A','Iac_max_A','rect_I','Kp_W_V','Ki_W_Vs'},k=pair{1};p.(k)=p.(k)*s/v;end
p.Cbus_F=p.Cbus_F*s/v^2;p.Rline_ohm=p.Rline_ohm*v^2/s;p.brake_R_ohm=p.brake_R_ohm*v^2/s;
p.gen_N=p.gen_N*n;p.Ke_LLpeak_V_rpm=p.Ke_LLpeak_V_rpm*v/n;
p.Rth_gen_K_W=p.Rth_gen_K_W/s;p.Rth_rect_K_W=p.Rth_rect_K_W/s;
end


