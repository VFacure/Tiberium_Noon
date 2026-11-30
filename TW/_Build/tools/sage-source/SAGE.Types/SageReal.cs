using System;
using System.Globalization;

namespace SAGE.Types;

public class SageReal : SageBase
{
	public const string DefaultValue = "0";

	public float Value
	{
		get
		{
			float num = 0f;
			try
			{
				return float.Parse(value, NumberFormatInfo.InvariantInfo);
			}
			catch
			{
				return float.PositiveInfinity;
			}
		}
	}

	public SageReal(string source)
	{
		RegEx = Constants.RegExReal;
		setValue(source);
	}

	protected override string parseDefine(string source)
	{
		throw new NotImplementedException();
	}
}
