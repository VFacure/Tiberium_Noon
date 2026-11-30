using System.Globalization;
using System.Text;

namespace SAGE;

public static class StringHasher
{
	private static byte[] _hashSign = new byte[2] { 48, 120 };

	public static void Hash(string value, out uint currentValue)
	{
		byte[] bytes = Encoding.UTF8.GetBytes(value);
		if (bytes.Length == 0)
		{
			currentValue = 0u;
			return;
		}
		if (bytes.Length == 10 && bytes[0] == _hashSign[0] && bytes[1] == _hashSign[1])
		{
			currentValue = uint.Parse(value.Substring(2), NumberStyles.HexNumber);
			return;
		}
		int num = bytes.Length / 4;
		int num2 = bytes.Length % 4;
		currentValue = (uint)bytes.Length;
		int num3 = 0;
		for (int num4 = num; num4 != 0; num4--)
		{
			currentValue += (uint)((bytes[num3 + 1] << 8) | bytes[num3]);
			currentValue ^= ((uint)((bytes[num3 + 3] << 8) | bytes[num3 + 2]) ^ (currentValue << 5)) << 11;
			currentValue += currentValue >> 11;
			num3 += 4;
		}
		switch (num2)
		{
		case 1:
			currentValue += bytes[num3];
			currentValue = (currentValue << 10) ^ currentValue;
			currentValue += currentValue >> 1;
			break;
		case 2:
			currentValue += (uint)((bytes[num3 + 1] << 8) | bytes[num3]);
			currentValue ^= currentValue << 11;
			currentValue += currentValue >> 17;
			break;
		case 3:
			currentValue += (uint)((bytes[num3 + 1] << 8) | bytes[num3]);
			currentValue ^= (currentValue ^ (uint)(bytes[num3 + 2] << 2)) << 16;
			currentValue += currentValue >> 11;
			break;
		}
		currentValue ^= currentValue << 3;
		currentValue += currentValue >> 5;
		currentValue ^= currentValue << 2;
		currentValue += currentValue >> 15;
		currentValue ^= currentValue << 10;
	}

	public static uint Hash(string value)
	{
		Hash(value, out var currentValue);
		return currentValue;
	}
}
