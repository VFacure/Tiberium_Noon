using SAGE.WrathEdXML.GameDefinition;

namespace SAGE;

public class StreamDefinition
{
	public string id { get; private set; }

	public string Description { get; private set; }

	public bool IsNameRequired { get; private set; }

	public StreamDefinition(StreamType stream)
	{
		id = stream.Name;
		Description = stream.Description;
		IsNameRequired = stream.IsNameRequired;
	}
}
