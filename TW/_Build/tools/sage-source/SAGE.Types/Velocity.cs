using System;
using System.Globalization;

namespace SAGE.Types;

public class Velocity : SageBase
{
	public const string DefaultValue = "0";

	public float Value => float.Parse(value, NumberFormatInfo.InvariantInfo) * 0.2f;

	public Velocity(string source)
	{
		RegEx = Constants.RegExReal;
		setValue(source);
	}

	protected override string parseDefine(string source)
	{
		throw new NotImplementedException();
	}
}
