$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
public class Forge {
    static Graphics g;
    static Random r = new Random(6140);
    static Color C(string s){return ColorTranslator.FromHtml("#"+s);}
    static SolidBrush B(string s){return new SolidBrush(C(s));}
    static string ink="101418", orange="ff912e", white="f6f2e7";
    static void Line(string c,float w,float x,float y,float a,float b){
        using(var p=new Pen(C(c),w))g.DrawLine(p,x,y,a,b);
    }
    static GraphicsPath Plate(int x,int y,int w,int h,int cut){
        GraphicsPath p=new GraphicsPath();
        p.AddPolygon(new Point[]{new Point(x+cut,y),new Point(x+w,y),new Point(x+w,y+h-cut),
            new Point(x+w-cut,y+h),new Point(x,y+h),new Point(x,y+cut)});
        return p;
    }
    static void Metal(int x,int y,int w,int h,int cut,string top,string bottom,int wear){
        using(var shape=Plate(x,y,w,h,cut)){
            using(var fill=new LinearGradientBrush(new Rectangle(x,y-1,w,h+2),C(top),C(bottom),90f))
                g.FillPath(fill,shape);
            var saved=g.Save();
            g.SetClip(shape,CombineMode.Intersect);
            for(int i=0;i<wear;i++){
                float px=r.Next(x-120,x+w),py=y+(float)r.NextDouble()*h;
                using(var p=new Pen(Color.FromArgb(r.Next(4,23), i%3==0?Color.White:Color.Black),.5f))
                    g.DrawLine(p,px,py,px+r.Next(4,190),py);
            }
            for(int i=0;i<wear/28;i++){
                float px=r.Next(x,x+w),py=r.Next(y,y+h);
                using(var p=new Pen(Color.FromArgb(r.Next(7,47),Color.White),.42f))
                    g.DrawLine(p,px,py,px+r.Next(1,17),py-r.Next(1,20));
            }
            g.Restore(saved);
            g.DrawPath(new Pen(Color.FromArgb(105,255,255,255),1),shape);
            Line("090c0e",2,x,y+h,x+w-cut,y+h);
        }
    }
    static void Words(string s,string font,float size,float x,float y,string c,bool bold){
        using(var f=new Font(font,size,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel))
            g.DrawString(s,f,B(c),x,y,StringFormat.GenericTypographic);
    }
    static void Bolt(int x,int y){
        g.FillEllipse(B("07090a"),x-8,y-7,16,17);
        using(var fill=new LinearGradientBrush(new Point(x,y-7),new Point(x,y+7),C("e1e2dd"),C("44494b")))
            g.FillEllipse(fill,x-6,y-6,12,12);
        Line("25282a",2,x-3,y+3,x+3,y-3);
    }
    static void Stripes(int x,int y,int n,int h,string color){
        for(int i=0;i<n;i++,x+=19)
            g.FillPolygon(B(color),new Point[]{new Point(x,y+h),new Point(x+10,y+h),new Point(x+20,y),new Point(x+10,y)});
    }
    static void Logo(string title,int x,int y,int w,int h){
        using(var path=new GraphicsPath()){
            path.AddString(title,new FontFamily("Impact"),0,160,new Point(0,0),StringFormat.GenericTypographic);
            var bb=path.GetBounds();
            path.Transform(new Matrix(w/bb.Width,0,0,h/bb.Height,x-bb.X*w/bb.Width,y-bb.Y*h/bb.Height));
            g.TranslateTransform(0,6);
            g.DrawPath(new Pen(C("080a0c"),5),path);
            g.FillPath(B("424648"),path);
            g.TranslateTransform(0,-6);
            using(var grad=new LinearGradientBrush(new Point(x,y-1),new Point(x,y+h+1),Color.White,Color.Black)){
                grad.InterpolationColors=new ColorBlend{Colors=new[]{C("f5f5ee"),C("b8c3ca"),C("879099"),C("d5dde2"),C("f7f7ee")},
                  Positions=new float[]{0,.44f,.51f,.91f,1}};
                g.FillPath(grad,path);
            }
            var saved=g.Save();
            g.SetClip(path,CombineMode.Intersect);
            for(int i=0;i<w*h/13;i++){
                int px=r.Next(x,x+w),py=r.Next(y,y+h);
                using(var p=new Pen(Color.FromArgb(r.Next(10,108),i%4==0?Color.White:Color.Black),.6f))
                    g.DrawLine(p,px,py,px+r.Next(1,10),py+(i%6==0?-3:0));
            }
            for(int i=0;i<30;i++){
                int px=r.Next(x,x+w),py=r.Next(y,y+h);
                Line("3e4346",1,px,py,px+6,py-11);
            }
            g.Restore(saved);
            g.DrawPath(new Pen(C("f2eee3"),.85f),path);
        }
    }
    static void Frame(int w,int h,bool light){
        for(int i=1;i<9;i++)g.FillPath(new SolidBrush(Color.FromArgb(21,0,0,0)),Plate(13+i,14+i,w-30,h-27,30));
        Metal(8,8,w-28,h-28,32,"acb5b9","343a3d",11000);
        Metal(11,11,w-34,h-34,30,"181d21","070a0b",2000);
        Metal(16,16,w-44,h-44,27,light?"f0f1eb":"343c41",light?"aab2b4":"101418",12000);
        for(int i=0;i<2;i++)for(int j=0;j<2;j++)Bolt(i==0?38:w-49,j==0?40:h-51);
    }
    static void Home(bool light){
        Frame(624,748,light);
        string fg=light?ink:white;
        Words("01  /  SUMMIT CAMP","Consolas",21,66,47,fg,true);
        Stripes(444,51,6,18,light?ink:orange);
        Metal(52,93,509,172,12,"111619","282f33",2100);
        Logo("HELLHOLE",68,113,477,121);
        for(int i=0;i<3;i++){
            int y=302+i*103;
            string label=new[]{"PLAY","SETTINGS","LOAD GAME"}[i];
            Metal(53,y,506,86,13,i==0?"ffb446":light?"fafaf6":"485157",i==0?"ec6816":light?"b2bcc2":"242a2e",1900);
            string col=i==0?ink:fg;
            Line(i==0?"bf5413":"758188",1,132,y+14,132,y+71);
            if(i==0){
                g.FillPolygon(B(ink),new[]{new Point(85,y+29),new Point(108,y+43),new Point(85,y+57)});
                Words("[ ENTER ]","Consolas",19,424,y+32,ink,true);
            } else if(i==1){
                for(int j=0;j<3;j++){
                    int cy=y+32+11*j;
                    Line(col,3,78,cy,108,cy);
                    g.FillRectangle(B(col),j==1?96:83,cy-4,6,8);
                }
            } else {
                g.DrawRectangle(new Pen(C(col),3),79,y+30,28,25);
                g.FillRectangle(B(col),83,y+31,17,8);
                g.FillRectangle(B(col),85,y+45,16,9);
            }
            Words(label,"Bahnschrift",32,158,y+23,col,true);
            if(i!=0){
                Line(col,3,521,y+35,529,y+43);
                Line(col,3,529,y+43,521,y+51);
            }
        }
        Line("728089",1,56,630,555,630);
        Words("ELEV.  +6,140 M","Consolas",20,64,651,fg,true);
        for(int i=0;i<27;i++)Line(fg,2,365+i*7,658,365+i*7,i%5==0?675:667);
    }
    static void Settings(bool light){
        Frame(1024,896,light);
        Metal(52,52,909,126,13,"161a1c","30373c",3900);
        Logo("SETTINGS",75,77,333,68);
        Words("HELLHOLE  /  01","Consolas",22,728,81,white,true);
        Stripes(733,118,9,15,orange);
    }
    static void Image(string dir,string name,int w,int h,Action<bool> draw){
        using(var b=new Bitmap(w*4,h*2,PixelFormat.Format32bppArgb))
        using(g=Graphics.FromImage(b)){
            g.SmoothingMode=SmoothingMode.AntiAlias;
            g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
            g.ScaleTransform(2,2);
            draw(false);
            g.TranslateTransform(w,0);
            draw(true);
            b.Save(Path.Combine(dir,name+".png"),ImageFormat.Png);
        }
    }
    public static void Build(string dir){
        Image(dir,"T_Foundry",624,748,Home);
        Image(dir,"T_Control",1024,896,Settings);
        string[] labels=File.ReadAllLines(Path.Combine(dir,"labels.txt"));
        using(var b=new Bitmap(2048,4096,PixelFormat.Format32bppArgb))
        using(g=Graphics.FromImage(b)){
            g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
            for(int i=0;i<labels.Length;i++)
                Words(labels[i],"Bahnschrift",68,4,i*96+4,"ffffff",true);
            b.Save(Path.Combine(dir,"T_Type.png"),ImageFormat.Png);
        }
    }
}
'@
[Forge]::Build($PSScriptRoot)
