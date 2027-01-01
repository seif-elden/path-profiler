// The program from sheet3.xlsx with the hand-written counters removed.
// The three loop limits come from the input file instead of being fixed.
#include <iostream>

using namespace std;

int square(int x);
int cube(int x);
int f1(int a, int b);
int f2(int a, int b);

int main()
{
    int n1, n2, n3;
    cin >> n1 >> n2 >> n3;

    for (int i = 1; i <= n1; i++)
    {
        int s = square(i);
        cout << i << " " << s;
        int c = cube(i);
        cout << " " << c << endl;
    }
    for (int i = 1; i <= n2; i++)
    {
        int s = square(i);
        cout << i << " " << s << endl;
    }
    for (int j = 1; j <= n3; j++)
    {
        f1(j, j + 1);
        if (j > 6) f2(j, j + 1);
    }
    return 0;
}

int square(int x)
{
    return x * x;
}

int cube(int x)
{
    return x * x * x;
}

int f1(int a, int b)
{
    for (int i = 1; i <= 5; i++)
    {
        int s1 = square(i);
        int c1 = cube(i);
        cout << s1 + c1;
    }
    return 0;
}

int f2(int a, int b)
{
    for (int i = 1; i <= 5; i++)
    {
        int s1 = square(i);
        int c1 = cube(i);
        int c2 = cube(i);
        cout << s1 + c1 + c2;
    }
    return 0;
}
