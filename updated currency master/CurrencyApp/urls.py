from django.urls import path

from . import views

urlpatterns = [path("", views.index, name="index"),
	       path('UserLogin', views.UserLogin, name="UserLogin"),
	       path('UserLoginAction', views.UserLoginAction, name="UserLoginAction"),	   
	       path('Signup', views.Signup, name="Signup"),
	       path('SignupAction', views.SignupAction, name="SignupAction"),
	       path('DefaultCurrency', views.DefaultCurrency, name="DefaultCurrency"),
	       path('DefaultCurrencyAction', views.DefaultCurrencyAction, name="DefaultCurrencyAction"),	
	       path('Aboutus', views.Aboutus, name="Aboutus"),
	       path('ViewPast', views.ViewPast, name="ViewPast"),	  
	       path('LiveCurrency', views.LiveCurrency, name="LiveCurrency"),
	       path('LiveCurrencyAction', views.LiveCurrencyAction, name="LiveCurrencyAction"),
]
