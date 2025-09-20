library(ggplot2)
library(extrafont)

colors <- c("Chevron" = "blue", "Lesser" = "red")

# This file will house all of the scripts to draw charts for
# "How Does Chevron Affect Agency Rulemaking? An Empirical Study"

chevron_def = function(x)(0.8/(1+exp(-x)))
lesser_def = function(x)(0.5/(1+exp(-x)))

ggplot(data=data.frame(x = 0), mapping = aes(x = x)) +
  xlim(0, 5) +
  theme_bw() +
  expand_limits(x = 0, y = 0) +
  theme(text=element_text(family="Century", size=11), 
        axis.ticks.y = element_blank(), 
        axis.ticks.x = element_blank()) +
  stat_function(fun = chevron_def, 
                aes(color = "Chevron"), 
                size = 1) +
  stat_function(fun = lesser_def, 
                aes(color = "Sub-Chevron"), 
                size = 1) +
  labs(x = "Procedural Effort",
       y = "Probability the Rule is Upheld",
       color = "Deference Regime")
ggsave("C:/Users/thech/OneDrive - law.nyu.edu/How Does Chevron Shape Agency Rulemaking, An Empirical Study/Results - Fed Reg/R graphs/Lesser v Chevron D(C).png")



e_u_chevron_8 = function(x)(16/(1+exp(-x))-x)
e_u_Lesser_8 = function(x)(10/(1+exp(-x))-x)

ggplot(data=data.frame(x = 0), mapping = aes(x = x)) +
  xlim(0, 5) +
  theme_bw() +
  theme(text=element_text(family="Century", size=11), 
        axis.ticks.y = element_blank(), 
        axis.ticks.x = element_blank()) +
  stat_function(fun = e_u_chevron_8, 
                aes(color = "Chevron"), 
                size = 1) +
  stat_function(fun = e_u_Lesser_8, 
                aes(color = "Sub-Chevron"), 
                size = 1) +
  expand_limits(x = 0, y = 0) +
  geom_point(aes(x=2.05, y=6.83), size=3, color="#00BFC4") +
  geom_point(aes(x=2.67, y=12.32), size=3, color="#F8766D") +
  labs(x = "Procedural Effort",
       y = "Expected Utility",
       color = "Deference Regime")
ggsave("C:/Users/thech/OneDrive - law.nyu.edu/How Does Chevron Shape Agency Rulemaking, An Empirical Study/Results - Fed Reg/R graphs/Lesser v Chevron E(U), B = 8.png")







# # # # #
# DEPRECATED







# 
# 
# # Expected utility equations for Chevron and Lesser, assuming 
# # benefit = 8
# e_u_chevron_8 = function(x)(8/(1+exp(-1*(x-1)))-x)
# e_u_Lesser_8 = function(x)(8/(1+exp(-0.5*(x-2)))-x)
# 
# ggplot(data=data.frame(x = 0), mapping = aes(x = x)) +
#   xlim(0, 10) +
#   theme_bw() +
#   theme(text=element_text(family="Century", size=11), 
#         axis.ticks.y = element_blank(), 
#         axis.ticks.x = element_blank()) +
#   stat_function(fun = e_u_chevron_8, 
#                 aes(color = "Chevron"), 
#                 size = 1) +
#   stat_function(fun = e_u_Lesser_8, 
#                 aes(color = "Sub-Chevron"), 
#                 size = 1) +
#   geom_point(aes(x=0, y=2.13), size=3, color="#00BFC4") +
#   geom_point(aes(x=2.82, y=4.06), size=3, color="#F8766D") +
#   labs(x = "Procedural Effort",
#        y = "Expected Utility",
#        color = "Deference Regime")
# ggsave("C:/Users/thech/OneDrive - law.nyu.edu/How Does Chevron Shape Agency Rulemaking, An Empirical Study/Results - Fed Reg/R graphs/Lesser v Chevron E(U), B = 8.png")
# 
# 
# # Same but with benefit = 16
# e_u_chevron_16 = function(x)(16/(1+exp(-1*(x-1)))-x)
# e_u_Lesser_16 = function(x)(16/(1+exp(-0.5*(x-2)))-x)
# 
# ggplot(data=data.frame(x = 0), mapping = aes(x = x)) +
#   xlim(0, 10) +
#   theme_bw() +
#   theme(text=element_text(family="Century", size=11), 
#         axis.ticks.y = element_blank(), 
#         axis.ticks.x = element_blank()) +
#   stat_function(fun = e_u_chevron_16, 
#                 aes(color = "Chevron"), 
#                 size = 1) +
#   stat_function(fun = e_u_Lesser_16, 
#                 aes(color = "Sub-Chevron"), 
#                 size = 1) +
#   geom_point(aes(x=5.6, y=8.15), size=3, color="#00BFC4") +
#   geom_point(aes(x=3.6, y=11.3), size=3, color="#F8766D") +
#   labs(x = "Procedural Effort",
#        y = "Expected Utility",
#        color = "Deference Regime")
# ggsave("C:/Users/thech/OneDrive - law.nyu.edu/How Does Chevron Shape Agency Rulemaking, An Empirical Study/Results - Fed Reg/R graphs/Lesser v Chevron E(U), B = 16.png")
# 
# 






# Trying it using a model where Chevron / lesser deference is exogenous


# Same but with benefit = 16
# e_u_chevron_16 = function(x)(24/(1+exp(-x))-x)
# e_u_Lesser_16 = function(x)(16/(1+exp(-x))-x)
# 
# ggplot(data=data.frame(x = 0), mapping = aes(x = x)) +
#   xlim(0, 10) +
#   theme_bw() +
#   theme(text=element_text(family="Century", size=11), 
#         axis.ticks.y = element_blank(), 
#         axis.ticks.x = element_blank()) +
#   stat_function(fun = e_u_chevron_16, 
#                 aes(color = "Chevron"), 
#                 size = 1) +
#   stat_function(fun = e_u_Lesser_16, 
#                 aes(color = "Sub-Chevron"), 
#                 size = 1) +
#   geom_point(aes(x=5.6, y=8.15), size=3, color="#00BFC4") +
#   geom_point(aes(x=3.6, y=11.3), size=3, color="#F8766D") +
#   labs(x = "Procedural Effort",
#        y = "Expected Utility",
#        color = "Deference Regime")
# ggsave("C:/Users/thech/OneDrive - law.nyu.edu/How Does Chevron Shape Agency Rulemaking, An Empirical Study/Results - Fed Reg/R graphs/Lesser v Chevron E(U), B = 16.png")
